'use client';

import React from 'react';

interface SidebarProps {
  activeTab: 'timeline' | 'inspector';
  events: any[];
  currentState: any;
  selectedEvent: any;
  setActiveTab: (tab: 'timeline' | 'inspector') => void;
  setSelectedEvent: (event: any) => void;
  timelineEndRef: React.RefObject<HTMLDivElement | null>;
  isCollapsed: boolean;
  setIsCollapsed: (collapsed: boolean) => void;
  sidebarWidth: number;
  setSidebarWidth: (width: number) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  events,
  currentState,
  selectedEvent,
  setActiveTab,
  setSelectedEvent,
  timelineEndRef,
  isCollapsed,
  setIsCollapsed,
  sidebarWidth,
  setSidebarWidth,
}) => {
  if (isCollapsed) {
    return (
      <div className="w-16 bg-[#111318]/95 backdrop-blur-xl border-l border-[#2C3340] flex flex-col items-center py-4 shrink-0 shadow-lg transition-all duration-300 z-20">
        <button
          onClick={() => setIsCollapsed(false)}
          className="w-10 h-10 rounded-xl bg-[#191D24] hover:bg-[#202530] text-[#949CA9] hover:text-[#F1F3F5] border border-[#2C3340] flex items-center justify-center transition-all shadow-sm cursor-pointer mb-6 group relative"
          title="Expand Sidebar"
        >
          <svg className="w-4 h-4 transition-transform group-hover:scale-110" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
          </svg>
        </button>

        <div className="flex flex-col items-center space-y-4 my-auto">
          <button
            onClick={() => { setIsCollapsed(false); setActiveTab('timeline'); }}
            className="w-10 h-10 rounded-xl bg-[#191D24] hover:bg-[#202530] text-[#4A709C] border border-[#2C3340] flex flex-col items-center justify-center transition-all shadow-sm cursor-pointer relative"
            title={`Timeline (${events.length})`}
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span className="absolute -top-1 -right-1 px-1.5 py-0.2 rounded-full bg-[#4A709C] text-[9px] font-mono text-white font-bold">
              {events.length}
            </span>
          </button>

          <button
            onClick={() => { setIsCollapsed(false); setActiveTab('inspector'); }}
            className="w-10 h-10 rounded-xl bg-[#191D24] hover:bg-[#202530] text-[#468B63] border border-[#2C3340] flex items-center justify-center transition-all shadow-sm cursor-pointer"
            title="State Inspector"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </button>
        </div>
      </div>
    );
  }

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.clientX;
    const startWidth = sidebarWidth;

    const onMouseMove = (moveEvent: MouseEvent) => {
      const delta = startX - moveEvent.clientX;
      const newWidth = Math.max(300, Math.min(850, startWidth + delta));
      setSidebarWidth(newWidth);
    };

    const onMouseUp = () => {
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mouseup', onMouseUp);
      document.body.style.cursor = 'default';
    };

    document.body.style.cursor = 'col-resize';
    window.addEventListener('mousemove', onMouseMove);
    window.addEventListener('mouseup', onMouseUp);
  };

  return (
    <div
      style={{ width: `${sidebarWidth}px` }}
      className="bg-[#111318]/95 backdrop-blur-xl border-l border-[#2C3340] flex flex-col shrink-0 shadow-xl transition-all duration-75 relative z-20 select-none"
    >
      {/* Draggable resize handle on left edge */}
      <div
        onMouseDown={handleMouseDown}
        className="absolute left-0 top-0 bottom-0 w-2 cursor-col-resize hover:bg-[#4A709C]/50 transition-colors z-30 group flex items-center justify-center"
        title="Drag to resize sidebar"
      >
        <div className="w-0.5 h-8 bg-[#2C3340] rounded-full group-hover:bg-[#4A709C] transition-colors" />
      </div>

      <div className="flex items-center justify-between border-b border-[#2C3340] bg-[#191D24]/50 p-1.5 pl-3">
        <div className="flex flex-1 gap-1.5">
          <button
            onClick={() => setActiveTab('timeline')}
            className={`flex-1 py-2 rounded-xl text-xs font-semibold tracking-wider uppercase transition-all flex items-center justify-center space-x-2 cursor-pointer ${
              activeTab === 'timeline'
                ? 'bg-[#191D24] text-[#F1F3F5] border border-[#2C3340] shadow-sm'
                : 'text-[#949CA9] hover:text-[#F1F3F5] hover:bg-[#191D24]/50 border border-transparent'
            }`}
          >
            <span>Event Timeline</span>
            <span className="px-1.5 py-0.2 rounded-full bg-[#202530] text-[10px] font-mono text-[#949CA9]">
              {events.length}
            </span>
          </button>
          <button
            onClick={() => setActiveTab('inspector')}
            className={`flex-1 py-2 rounded-xl text-xs font-semibold tracking-wider uppercase transition-all flex items-center justify-center space-x-2 cursor-pointer ${
              activeTab === 'inspector'
                ? 'bg-[#191D24] text-[#F1F3F5] border border-[#2C3340] shadow-sm'
                : 'text-[#949CA9] hover:text-[#F1F3F5] hover:bg-[#191D24]/50 border border-transparent'
            }`}
          >
            <span>State Inspector</span>
          </button>
        </div>

        <button
          onClick={() => setIsCollapsed(true)}
          className="ml-2 w-8 h-8 rounded-xl bg-[#191D24] hover:bg-[#202530] text-[#949CA9] hover:text-[#F1F3F5] border border-[#2C3340] flex items-center justify-center transition-all shadow-sm cursor-pointer shrink-0"
          title="Collapse Sidebar"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7M5 5l7 7-7 7" />
          </svg>
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar">
        {activeTab === 'timeline' ? (
          events.length === 0 ? (
            <div className="text-center text-[#949CA9] py-16 px-4 text-xs bg-[#191D24]/40 rounded-xl border border-[#2C3340]">
              <svg className="w-8 h-8 mx-auto mb-3 text-[#949CA9]/60" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              No events recorded yet. Click &quot;Patient Intake&quot; or start the analysis above to watch agents execute in real-time.
            </div>
          ) : (
            events.map((ev, idx) => (
              <div
                key={idx}
                onClick={() => setSelectedEvent(ev)}
                className={`p-3.5 rounded-xl border text-xs cursor-pointer transition-all ${
                  selectedEvent === ev
                    ? 'bg-[#191D24] border-[#4A709C] shadow-md'
                    : 'bg-[#191D24]/60 border-[#2C3340] hover:border-[#4A709C]/50 hover:bg-[#191D24]'
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-mono text-[#949CA9] font-semibold bg-[#202530] px-2 py-0.5 rounded text-[11px]">#{ev.seq}</span>
                  <span className="text-[10px] text-[#949CA9] font-mono">
                    {new Date(ev.timestamp).toLocaleTimeString()}
                  </span>
                </div>

                <div className="font-semibold text-[#F1F3F5] capitalize flex items-center space-x-2">
                  <span
                    className={`w-2 h-2 rounded-full ${
                      ev.event.includes('start')
                        ? 'bg-[#4A709C]'
                        : ev.event.includes('end') || ev.event.includes('complete')
                        ? 'bg-[#468B63]'
                        : ev.event.includes('error')
                        ? 'bg-[#A84848]'
                        : 'bg-[#C29B38]'
                    }`}
                  />
                  <span>{ev.event.replace('_', ' ')}</span>
                  {ev.node_name && <span className="text-[#949CA9] font-normal">({ev.node_name})</span>}
                </div>

                {ev.message && ev.message !== '{}' && (
                  <div className="mt-1.5 text-[#949CA9] text-[11px] font-mono truncate bg-[#111318]/70 p-2 rounded border border-[#2C3340]">
                    {ev.message}
                  </div>
                )}

                {ev.error && (
                  <div className="mt-1.5 text-[#A84848] font-mono text-[11px] truncate bg-[#A84848]/10 p-2 rounded border border-[#A84848]/30">
                    Error: {ev.error}
                  </div>
                )}
              </div>
            ))
          )
        ) : (
          <div className="space-y-4">
            <div className="bg-[#191D24] p-4 rounded-xl border border-[#2C3340] shadow-sm">
              <h3 className="text-xs font-bold text-[#949CA9] uppercase tracking-wider mb-2.5 flex items-center justify-between">
                <span>Celery Task Result & State</span>
                <span className="w-2 h-2 rounded-full bg-[#468B63]" />
              </h3>
              <pre className="text-[11px] font-mono text-[#468B63] whitespace-pre-wrap overflow-x-auto bg-[#111318] p-3 rounded-lg border border-[#2C3340] custom-scrollbar">
                {JSON.stringify(currentState, null, 2)}
              </pre>
            </div>

            {selectedEvent && (
              <div className="bg-[#191D24] p-4 rounded-xl border border-[#2C3340] shadow-sm">
                <h3 className="text-xs font-bold text-[#949CA9] uppercase tracking-wider mb-2.5 flex items-center justify-between">
                  <span>Selected Event Details</span>
                  <span className="font-mono text-[#4A709C]">#{selectedEvent.seq}</span>
                </h3>
                <pre className="text-[11px] font-mono text-[#4A709C] whitespace-pre-wrap overflow-x-auto bg-[#111318] p-3 rounded-lg border border-[#2C3340] custom-scrollbar">
                  {JSON.stringify(selectedEvent, null, 2)}
                </pre>
              </div>
            )}
          </div>
        )}
        <div ref={timelineEndRef} />
      </div>
    </div>
  );
};
