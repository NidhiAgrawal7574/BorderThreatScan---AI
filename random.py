st.markdown("""
    <div style="text-align:center; padding: 16px 0 24px 0;">
        <svg width="72" height="72" viewBox="0 0 72 72" fill="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="shieldGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#1B4F8A"/>
                    <stop offset="100%" stop-color="#0D3060"/>
                </linearGradient>
            </defs>
            <path d="M36 4 L62 14 L62 36 C62 52 50 63 36 68 C22 63 10 52 10 36 L10 14 Z" fill="url(#shieldGrad)" stroke="#2563EB" stroke-width="1"/>
            <path d="M36 12 L55 20 L55 36 C55 48 46 57 36 61 C26 57 17 48 17 36 L17 20 Z" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
            <circle cx="36" cy="37" r="11" fill="none" stroke="rgba(255,255,255,0.9)" stroke-width="1.2"/>
            <line x1="36" y1="22" x2="36" y2="30" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="36" y1="44" x2="36" y2="52" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="21" y1="37" x2="29" y2="37" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="43" y1="37" x2="51" y2="37" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <circle cx="36" cy="37" r="2.5" fill="white"/>
            <line x1="28" y1="19" x2="44" y2="19" stroke="rgba(255,255,255,0.3)" stroke-width="0.8"/>
        </svg>
        <div style="font-size:14px;font-weight:700;color:#1B4F8A;letter-spacing:3px;margin-top:8px;">BORDERSCAN</div>
        <div style="font-size:9px;color:#9CA3AF;letter-spacing:3px;margin-top:3px;">THREAT INTELLIGENCE</div>
        <div style="width:40px;height:1px;background:linear-gradient(to right,transparent,#1B4F8A,transparent);margin:8px auto 0 auto;"></div>
    </div>
    """, unsafe_allow_html=True)

    stats, _, _ = get_stats()
    total = sum(stats.values()) if stats else 0
    high  = stats.get('HIGH',   0) if stats else 0
    med   = stats.get('MEDIUM', 0) if stats else 0
    low   = stats.get('LOW',    0) if stats else 0

    st.markdown(f"""
    <div class="sidebar-section">
        <div class="sidebar-title">Live System Stats</div>
        <div class="sidebar-item">Total Scans &nbsp;<strong>{total}</strong></div>
        <div class="sidebar-item" style="color:#DC2626">HIGH Threats &nbsp;<strong>{high}</strong></div>
        <div class="sidebar-item" style="color:#D97706">MEDIUM Threats &nbsp;<strong>{med}</strong></div>
        <div class="sidebar-item" style="color:#4A5E3A">LOW Threats &nbsp;<strong>{low}</strong></div>
    </div>
    <div class="sidebar-section">
        <div class="sidebar-title">System Configuration</div>
        <div class="sidebar-item">ML Model: Random Forest</div>
        <div class="sidebar-item">Explainability: SHAP</div>
        <div class="sidebar-item">AI Agent: Ollama Gemma3</div>
        <div class="sidebar-item">Database: SQLite</div>
        <div class="sidebar-badge">v1.0 — ACTIVE</div>
    </div>
    <div class="sidebar-section">
        <div class="sidebar-title">Monitored Zones</div>
        <div class="sidebar-item">&#128309; Zone A &mdash; High Priority</div>
        <div class="sidebar-item">&#128993; Zone B &mdash; Medium Priority</div>
        <div class="sidebar-item">&#128994; Zone C &mdash; Standard</div>
        <div class="sidebar-item">&#128994; Zone D &mdash; Standard</div>
    </div>
    """, unsafe_allow_html=True)

    from datetime import datetime
    st.caption(f"Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
