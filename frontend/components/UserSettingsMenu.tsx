'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Settings, LogOut, Shield } from 'lucide-react';
import { useAuth } from '@/features/auth/use-auth.hook';

export function UserSettingsMenu() {
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const { user, logout, isLoggingOut } = useAuth();

  // Close dropdown on outside click (mousedown or touchstart)
  useEffect(() => {
    function handleClickOutside(event: MouseEvent | TouchEvent) {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('touchstart', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('touchstart', handleClickOutside);
    };
  }, []);

  return (
    <div className="relative" ref={menuRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="p-2.5 bg-[#191D24] hover:bg-[#202530] text-[#F1F3F5] rounded-xl text-xs font-medium transition-all border border-[#2C3340] hover:border-[#4A709C]/40 shadow-sm flex items-center justify-center cursor-pointer active:scale-95"
        title="Settings & Account"
      >
        <Settings className="w-4 h-4 text-[#4A709C]" />
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-64 bg-[#191D24] border border-[#2C3340] rounded-2xl shadow-2xl py-2 z-50 animate-in fade-in zoom-in-95 duration-150">
          <div className="px-4 py-3 border-b border-[#2C3340]">
            <p className="text-xs font-semibold text-[#F1F3F5] truncate">{user?.name || 'Clinician'}</p>
            <p className="text-[11px] text-[#949CA9] truncate font-mono mt-0.5">{user?.email || 'clinician@mediagent.ai'}</p>
            <div className="mt-2 flex items-center space-x-1.5 bg-[#111318] px-2 py-1 rounded-lg border border-[#2C3340] w-fit">
              <Shield className="w-3 h-3 text-[#468B63]" />
              <span className="text-[10px] font-mono text-[#468B63] uppercase tracking-wider font-semibold">{user?.plan || 'Free'} Plan</span>
            </div>
          </div>

          <div className="py-1">
            <button
              onClick={() => {
                setIsOpen(false);
                logout();
              }}
              disabled={isLoggingOut}
              className="w-full px-4 py-2.5 text-xs text-left text-[#A84848] hover:bg-[#A84848]/10 flex items-center space-x-2.5 transition-colors cursor-pointer font-medium disabled:opacity-50"
            >
              <LogOut className="w-4 h-4" />
              <span>{isLoggingOut ? 'Logging out...' : 'Log out'}</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
