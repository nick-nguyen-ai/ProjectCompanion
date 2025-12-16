export default function PlaceholderPage({ title, icon }: { title: string, icon: string }) {
    return (
        <>
            <div className="page-header">
                <div className="header-content">
                    <div className="breadcrumb">
                        <span>Projects</span>
                        <span className="separator">/</span>
                        <span className="current">Customer Service AI Validation</span>
                    </div>
                    <h1 className="page-title">{icon} {title}</h1>
                    <p className="page-subtitle">This feature is currently under development.</p>
                </div>
            </div>

            <div className="content-grid" style={{ gridTemplateColumns: '1fr' }}>
                <div className="content-section" style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>
                    <div style={{ fontSize: '48px', marginBottom: '16px' }}>🚧</div>
                    <h2 style={{ fontSize: '20px', fontWeight: 600, color: '#1e293b', marginBottom: '8px' }}>Coming Soon</h2>
                    <p>The <strong>{title}</strong> module is part of the Phase 2 rollout.</p>
                </div>
            </div>
        </>
    );
}
