"use client";

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useEffect, useState } from 'react';

export default function TopNav() {
    const pathname = usePathname();
    const [sidebarMode, setSidebarMode] = useState(false);

    useEffect(() => {
        // Initial load check, default to Top (false) if not set, or mirror legacy logic
        // Legacy logic: input.checked = localStorage.getItem('ui2_layout') !== 'top'; 
        // This means default is SideBar if null? 
        // "layout-toggle.js": localStorage.getItem('ui2_layout') !== 'top'
        // Yes, default was Sidebar. But let's check styles. By default html doesn't have class.
        // If JS adds it, then it is sidebar.

        const savedLayout = localStorage.getItem('ui2_layout');
        const isSidebar = savedLayout !== 'top';
        setSidebarMode(isSidebar);
        if (isSidebar) {
            document.documentElement.classList.add('sidebar-mode');
        } else {
            document.documentElement.classList.remove('sidebar-mode');
        }
    }, []);

    const toggleLayout = (checked: boolean) => {
        setSidebarMode(checked);
        if (checked) {
            document.documentElement.classList.add('sidebar-mode');
            localStorage.setItem('ui2_layout', 'sidebar');
        } else {
            document.documentElement.classList.remove('sidebar-mode');
            localStorage.setItem('ui2_layout', 'top');
        }
    };

    const navItems = [
        { href: '/', icon: '⊞', label: 'Home' },
        { href: '/atlas', icon: '🗺', label: 'Atlas' },
        { href: '/reports', icon: '📄', label: 'Reports' },
        { href: '/graph', icon: '☊', label: 'Graph' },
        { href: '/knowledge', icon: '📚', label: 'Knowledge' },
        { href: '/workflows', icon: '⚡', label: 'Workflows' },
        { href: '/tasks', icon: '☑', label: 'Tasks' },
        { href: '/delegation', icon: '👥', label: 'Delegation' },
        { href: '/evals', icon: '📊', label: 'Evals' },
        { href: '/issues', icon: '⚠', label: 'Issues' },
    ];

    return (
        <header className="top-nav">
            <div className="nav-left">
                <div className="brand">
                    <span className="brand-name">AIGMV Notebook</span>
                </div>
                <nav className="horizontal-nav">
                    {navItems.map((item) => (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`nav-link ${pathname === item.href ? 'active' : ''}`}
                        >
                            <span className="nav-icon">{item.icon}</span>
                            <span className="nav-text">{item.label}</span>
                        </Link>
                    ))}
                </nav>
            </div>
            <div className="nav-right">
                {/* Toggle Switch */}
                <div className="layout-toggle-wrapper" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '2px', marginLeft: sidebarMode ? 0 : '12px' }}>
                    <label className="switch-btn" title="Toggle Sidebar Layout">
                        <input type="checkbox" checked={sidebarMode} onChange={(e) => toggleLayout(e.target.checked)} />
                        <span className="slider round"></span>
                    </label>
                    <span style={{ fontSize: '10px', fontWeight: 600, color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Sidebar</span>
                </div>

                <select className="project-dropdown">
                    <option>Customer Service AI Validation</option>
                    <option>Risk Assessment Model V2</option>
                    <option>Document Processing Agent</option>
                </select>
                <div className="user-menu">
                    <span className="user-name">Sarah Chen</span>
                    <div className="user-avatar">SC</div>
                </div>
            </div>
        </header>
    );
}
