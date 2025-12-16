"use client";

import { useState, useEffect, useRef } from 'react';
import { usePathname } from 'next/navigation';

export default function ChatPanel() {
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([
        { role: 'agent', content: 'Hello! I am your AI assistant for this notebook. How can I help you regarding the project context, reports, or agent graph?' }
    ]);
    const [input, setInput] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const panelRef = useRef<HTMLDivElement>(null);
    const toggleBtnRef = useRef<HTMLButtonElement>(null);
    const pathname = usePathname();

    // Close on route change
    useEffect(() => {
        setIsOpen(false);
    }, [pathname]);

    // Close on click outside
    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (
                isOpen &&
                panelRef.current &&
                !panelRef.current.contains(event.target as Node) &&
                toggleBtnRef.current &&
                !toggleBtnRef.current.contains(event.target as Node)
            ) {
                setIsOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
        };
    }, [isOpen]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = () => {
        if (!input.trim()) return;

        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsTyping(true);

        // Simulate AI response
        setTimeout(() => {
            const aiResponses = [
                "I can certainly help with that. Based on the current project context, we are in the Testing phase.",
                "That's a great question. The latest validation report indicates a 98.5% pass rate.",
                "I've noted that down. Would you like me to generate a summary of the recent issues?",
                "Checking the agent graph... It seems the 'Router' node is handling the majority of traffic."
            ];
            const randomResponse = aiResponses[Math.floor(Math.random() * aiResponses.length)];
            setMessages(prev => [...prev, { role: 'agent', content: randomResponse }]);
            setIsTyping(false);
        }, 1000);
    };

    return (
        <>
            {/* Toggle Button */}
            <button
                ref={toggleBtnRef}
                className="chat-toggle-btn"
                onClick={() => setIsOpen(!isOpen)}
                title="Toggle AI Chat"
            >
                <span className="chat-toggle-icon">✨</span>
            </button>

            {/* Chat Panel */}
            <div ref={panelRef} className={`chat-panel ${isOpen ? 'open' : ''}`}>
                <div className="chat-header">
                    <div className="chat-title">
                        <span className="chat-title-icon">✨</span>
                        AI Assistant
                    </div>
                    <button className="chat-close-btn" onClick={() => setIsOpen(false)}>×</button>
                </div>

                <div className="chat-messages">
                    {messages.map((msg, idx) => (
                        <div key={idx} className={`message ${msg.role}`}>
                            <div className="message-bubble">{msg.content}</div>
                            <div className="message-meta">
                                {msg.role === 'agent' ? 'AI Assistant' : 'You'} • Just now
                            </div>
                        </div>
                    ))}
                    {isTyping && (
                        <div className="message agent">
                            <div className="message-bubble">...</div>
                        </div>
                    )}
                    <div ref={messagesEndRef} />
                </div>

                <div className="chat-input-area">
                    <textarea
                        className="chat-input"
                        placeholder="Ask anything..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter' && !e.shiftKey) {
                                e.preventDefault();
                                handleSend();
                            }
                        }}
                        rows={1}
                    />
                    <button
                        className="chat-send-btn"
                        disabled={!input.trim()}
                        onClick={handleSend}
                    >
                        ➤
                    </button>
                </div>
            </div>
        </>
    );
}
