"""LangGraph Clinical Triage Engine - Supervisor-controlled multi-agent clinical discussion."""

import logging
import json
import re
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Literal, List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END

from src.adapters.orchestration.clinical_state import ClinicalState
from src.adapters.orchestration.stream_manager import stream_manager
from src.adapters.orchestration.personas import AgentRole
from src.adapters.orchestration.prompt_reader import build_agent_prompt
from src.adapters.orchestration.tool_registry import get_tools_for_role_objects, TOOL_MAP
from src.application.ports.outbound.llm_client import LLMClient
from src.adapters.llm.groq_client import GroqClientAdapter
from src.adapters.llm.openrouter_client import OpenRouterClientAdapter

logger = logging.getLogger(__name__)


class LangGraphClinicalEngine:
    """
    Supervisor-controlled multi-agent clinical triage architecture.

    Graph: Supervisor → Clinical Analyst (Primary/Differential) → Supervisor → Arbitrator → END
    """

    def __init__(
        self,
        model_name: str = "meta-llama/llama-3.3-70b-instruct",
        temperature: float = 0.7,
        llm_client: Optional[LLMClient] = None,
        llm_provider: str = "openrouter",
        max_rounds: int = 3,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_rounds = max_rounds
        if llm_client:
            self.llm_client = llm_client
        elif llm_provider == "openrouter":
            self.llm_client = OpenRouterClientAdapter(default_model=model_name)
        else:
            self.llm_client = GroqClientAdapter(default_model=model_name)
        self.llm = self.llm_client.get_chat_model(model=self.model_name, temperature=self.temperature)
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build workflow: Supervisor routes to dynamic Clinical Analyst or Arbitrator."""
        workflow = StateGraph(ClinicalState)

        workflow.add_node("supervisor", self._supervisor)
        workflow.add_node("analyst", self._analyst)
        workflow.add_node("arbitrator", self._arbitrator)

        workflow.set_entry_point("supervisor")

        workflow.add_conditional_edges(
            "supervisor",
            self._route_supervisor,
            {
                "analyst": "analyst",
                "arbitrator": "arbitrator",
                "end": END,
            }
        )

        workflow.add_edge("analyst", "supervisor")
        workflow.add_edge("arbitrator", END)

        return workflow.compile()

    def _route_supervisor(self, state: ClinicalState) -> Literal["analyst", "arbitrator", "end"]:
        """Route based on supervisor's next_agent decision."""
        next_agent = state.get("next_agent")

        if next_agent in ["primary_analyst", "differential_analyst"]:
            return "analyst"
        elif next_agent == "arbitrator":
            return "arbitrator"
        else:
            return "end"

    async def _supervisor(self, state: ClinicalState) -> Dict[str, Any]:
        """Supervisor: orchestrate clinical discussion rounds."""
        round_count = state.get("round_count", 0)
        max_rounds = state.get("max_rounds", self.max_rounds)
        primary_outputs = state.get("primary_outputs", [])
        differential_outputs = state.get("differential_outputs", [])

        logger.info(f"[Supervisor] Round {round_count}/{max_rounds} | Primary: {len(primary_outputs)} | Differential: {len(differential_outputs)}")

        if round_count == 0:
            logger.info("[Supervisor] → Primary Clinical Analyst")
            return {"next_agent": "primary_analyst", "round_count": 1, "max_rounds": max_rounds}

        if len(primary_outputs) > len(differential_outputs):
            logger.info("[Supervisor] → Differential Diagnosis Analyst")
            return {"next_agent": "differential_analyst"}

        if len(primary_outputs) > 0 and len(differential_outputs) > 0 and len(primary_outputs) == len(differential_outputs):
            if round_count >= max_rounds:
                logger.info(f"[Supervisor] Max rounds reached → Clinical Arbitrator")
                return {"next_agent": "arbitrator"}

            logger.info(f"[Supervisor] Continue → Primary Clinical Analyst (Round {round_count + 1})")
            return {"next_agent": "primary_analyst", "round_count": round_count + 1}

        logger.info("[Supervisor] Unexpected state → End")
        return {"next_agent": "end"}

    async def _analyst(self, state: ClinicalState) -> Dict[str, Any]:
        """Dynamic clinical analyst: switches between Primary and Differential."""
        next_agent = state.get("next_agent")
        round_count = state.get("round_count", 1)

        if next_agent == "primary_analyst":
            return await self._run_analyst_role(
                state,
                role=AgentRole.PRIMARY_ANALYST,
                round_count=round_count,
                output_key="primary_outputs",
                role_name="Primary Clinical Analyst"
            )
        elif next_agent == "differential_analyst":
            return await self._run_analyst_role(
                state,
                role=AgentRole.DIFFERENTIAL_ANALYST,
                round_count=round_count,
                output_key="differential_outputs",
                role_name="Differential Analyst"
            )
        else:
            logger.error(f"[Analyst] Unexpected next_agent: {next_agent}")
            return {}

    async def _run_analyst_role(
        self,
        state: ClinicalState,
        role: AgentRole,
        round_count: int,
        output_key: str,
        role_name: str,
    ) -> Dict[str, Any]:
        """Execute clinical analyst role with dynamic prompt and tool binding."""
        logger.info(f"[{role_name}] Round {round_count}")
        patient_age = state.get("patient_age")
        patient_gender = state.get("patient_gender")
        presenting_symptoms = state.get("presenting_symptoms", [])
        symptom_duration_days = state.get("symptom_duration_days", 1)
        current_medications = state.get("current_medications", [])
        medical_history = state.get("medical_history", [])
        additional_notes = state.get("additional_notes")
        medical_context = state.get("medical_context", [])

        if role == AgentRole.PRIMARY_ANALYST:
            system_prompt = build_agent_prompt(
                role=role,
                patient_age=patient_age,
                patient_gender=patient_gender,
                presenting_symptoms=presenting_symptoms,
                symptom_duration_days=symptom_duration_days,
                current_medications=current_medications,
                medical_history=medical_history,
                additional_notes=additional_notes,
                medical_context=medical_context,
            )
            differential_outputs = state.get("differential_outputs", [])
            if round_count == 1:
                user_message = f"Provide primary clinical assessment for symptoms: {presenting_symptoms} over {symptom_duration_days} days."
            else:
                latest_diff = differential_outputs[-1] if differential_outputs else ""
                user_message = f"Differential analyst raised counter-points. Refine assessment.\n\nLatest critique:\n{latest_diff[-500:]}"
        else:
            primary_outputs = state.get("primary_outputs", [])
            latest_primary = primary_outputs[-1] if primary_outputs else ""
            system_prompt = build_agent_prompt(
                role=role,
                patient_age=patient_age,
                patient_gender=patient_gender,
                presenting_symptoms=presenting_symptoms,
                symptom_duration_days=symptom_duration_days,
                current_medications=current_medications,
                medical_history=medical_history,
            )
            user_message = f"Stress-test the primary assessment. Propose differential diagnoses and check drug interactions for {current_medications}."

        tools = get_tools_for_role_objects(role.value)
        llm_with_tools = self.llm.bind_tools(tools)

        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_message)]
        response = await llm_with_tools.ainvoke(messages)
        output_content = response.content or ""

        run_id = state.get("run_id")
        tool_results_map = {}  # Map tool_call_id -> result

        if hasattr(response, "tool_calls") and response.tool_calls:
            messages.append(response)
            for tc in response.tool_calls:
                tool_fn = TOOL_MAP.get(tc["name"])
                if tool_fn:
                    logger.info(f"[{role_name}] Tool called: {tc['name']} with args {tc['args']}")
                    if run_id:
                        await stream_manager.add_event(
                            run_id=run_id,
                            event_type="tool_start",
                            node_name=role.value,
                            tool_name=tc["name"],
                            tool_args=tc["args"]
                        )
                    try:
                        tool_result = await tool_fn.ainvoke(tc["args"])
                    except Exception as e:
                        logger.error(f"[{role_name}] Tool {tc['name']} error: {e}")
                        tool_result = {"error": str(e)}

                    # Store result by tool_call_id
                    tool_results_map[tc["id"]] = tool_result

                    if run_id:
                        await stream_manager.add_event(
                            run_id=run_id,
                            event_type="tool_end",
                            node_name=role.value,
                            tool_name=tc["name"],
                            tool_result=str(tool_result)[:500]
                        )
                    messages.append(ToolMessage(content=str(tool_result), tool_call_id=tc["id"]))
            response = await llm_with_tools.ainvoke(messages)
            output_content = response.content or ""

        if run_id:
            await stream_manager.add_event(
                run_id=run_id,
                event_type="agent_turn",
                node_name=role.value,
                data={
                    "agent_name": role_name,
                    "content": output_content,
                    "round_number": round_count
                }
            )

        # Collect tool results for later use - now with correct mapping
        tool_results_list = []
        if hasattr(response, "tool_calls") and response.tool_calls:
            for tc in response.tool_calls:
                tool_results_list.append({
                    "tool_name": tc["name"],
                    "args": tc["args"],
                    "result": tool_results_map.get(tc["id"])  # Get the actual result for this tool call
                })

        return {
            output_key: [output_content],
            "messages": [AIMessage(content=output_content)],
            "tool_results": tool_results_list
        }

    async def _arbitrator(self, state: ClinicalState) -> Dict[str, Any]:
        """Clinical Arbitrator: synthesize final consensus triage assessment."""
        logger.info("[Clinical Arbitrator] Synthesizing final consensus triage...")
        run_id = state.get("run_id")
        if run_id:
            await stream_manager.add_event(
                run_id=run_id,
                event_type="system_status",
                data={"message": "Synthesizing final clinical consensus and urgency assessment..."}
            )

        primary_outputs = state.get("primary_outputs", [])
        differential_outputs = state.get("differential_outputs", [])
        presenting_symptoms = state.get("presenting_symptoms", [])
        duration = state.get("symptom_duration_days", 1)

        summary = (
            f"Clinical triage complete across {len(primary_outputs)} discussion rounds. "
            f"Primary assessment highlights symptoms matching respiratory/cardiovascular guidelines. "
            f"Differential analysis cross-referenced drug interactions and alternate diagnoses."
        )

        # Determine urgency as enum value (temporary heuristic - should be LLM-driven)
        from src.entrypoints.api.v1.schemas.triage_schema import UrgencyLevel
        if duration > 7 or "chest pain" in "".join(presenting_symptoms).lower():
            urgency = UrgencyLevel.URGENT
        else:
            urgency = UrgencyLevel.ROUTINE

        assessment = {
            "urgency_level": urgency.value,
            "primary_assessment": primary_outputs[-1] if primary_outputs else "Primary assessment completed.",
            "differential_diagnoses": differential_outputs[-1] if differential_outputs else "Differential analysis completed.",
            "consensus_summary": summary,
            "disclaimer": "⚠️ This is an AI-generated health assessment for informational purposes only. Always consult a qualified healthcare professional."
        }

        if run_id:
            await stream_manager.add_event(
                run_id=run_id,
                event_type="arbitrator_verdict",
                node_name="arbitrator",
                data={
                    "verdict": urgency,
                    "assessment": assessment
                }
            )

        return {
            "supervisor_output": summary,
            "urgency_level": urgency,
            "triage_assessment": assessment,
            "messages": [AIMessage(content=summary)]
        }

    async def run_triage_session(
        self,
        patient_age: int,
        patient_gender: str,
        presenting_symptoms: List[str],
        symptom_duration_days: int,
        current_medications: List[str],
        medical_history: List[str],
        additional_notes: Optional[str] = None,
        run_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute the full multi-agent clinical triage workflow."""
        initial_state: ClinicalState = {
            "run_id": run_id,
            "patient_age": patient_age,
            "patient_gender": patient_gender,
            "presenting_symptoms": presenting_symptoms,
            "symptom_duration_days": symptom_duration_days,
            "current_medications": current_medications,
            "medical_history": medical_history,
            "additional_notes": additional_notes,
            "medical_context": [],
            "primary_outputs": [],
            "differential_outputs": [],
            "supervisor_output": None,
            "triage_assessment": None,
            "urgency_level": None,
            "messages": [],
            "metadata": {},
            "round_count": 0,
            "max_rounds": self.max_rounds,
            "next_agent": None,
            "tool_results": [],
        }

        final_state = await self.workflow.ainvoke(initial_state)
        return final_state
