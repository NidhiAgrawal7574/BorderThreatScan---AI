import plotly.graph_objects as go
import sqlite3

def get_zone_threat_matrix():
    conn = sqlite3.connect('threats.db')
    c = conn.cursor()
    c.execute("""
        SELECT location_zone, threat_label, COUNT(*) 
        FROM predictions 
        GROUP BY location_zone, threat_label
    """)
    rows = c.fetchall()
    conn.close()

    zones = ['Zone_A', 'Zone_B', 'Zone_C', 'Zone_D']
    data  = {z: {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0} for z in zones}
    for zone, level, count in rows:
        if zone in data and level in data[zone]:
            data[zone][level] = count
    return data, zones

def build_zone_heatmap():
    data, zones = get_zone_threat_matrix()

    zone_labels = [z.replace('_', ' ') for z in zones]
    high_vals   = [data[z]['HIGH']   for z in zones]
    medium_vals = [data[z]['MEDIUM'] for z in zones]
    total_vals  = [data[z]['HIGH'] + data[z]['MEDIUM'] + data[z]['LOW'] for z in zones]

    x_positions = [1, 3, 5, 7]
    width = 0.6

    fig = go.Figure()

    for i, zone in enumerate(zones):
        x = x_positions[i]
        h = high_vals[i]
        m = medium_vals[i]
        t = total_vals[i]

        # HIGH triangle — coral/red
        fig.add_trace(go.Scatter(
            x=[x - width, x, x + width, x - width],
            y=[0, h, 0, 0],
            fill='toself',
            fillcolor='rgba(220, 38, 38, 0.75)',
            line=dict(color='rgba(220, 38, 38, 0)', width=0),
            mode='lines',
            name='HIGH' if i == 0 else None,
            showlegend=(i == 0),
            legendgroup='HIGH',
            hovertemplate=f"<b>{zone.replace('_',' ')}</b><br>HIGH: {h}<extra></extra>"
        ))

        # MEDIUM triangle — teal/blue (smaller, in front)
        fig.add_trace(go.Scatter(
            x=[x - width * 0.6, x, x + width * 0.6, x - width * 0.6],
            y=[0, m, 0, 0],
            fill='toself',
            fillcolor='rgba(27, 79, 138, 0.65)',
            line=dict(color='rgba(27, 79, 138, 0)', width=0),
            mode='lines',
            name='MEDIUM' if i == 0 else None,
            showlegend=(i == 0),
            legendgroup='MEDIUM',
            hovertemplate=f"<b>{zone.replace('_',' ')}</b><br>MEDIUM: {m}<extra></extra>"
        ))

        # HIGH value label at tip
        if h > 0:
            fig.add_annotation(
                x=x, y=h + max(high_vals) * 0.05,
                text=str(h),
                showarrow=False,
                font=dict(size=13, color='#DC2626', family='Inter'),
                xanchor='center'
            )

        # MEDIUM value label (offset slightly)
        if m > 0:
            fig.add_annotation(
                x=x + width * 0.5,
                y=m + max(high_vals) * 0.04,
                text=str(m),
                showarrow=False,
                font=dict(size=11, color='#1B4F8A', family='Inter'),
                xanchor='center'
            )

        # Zone label at bottom
        fig.add_annotation(
            x=x, y=-max(high_vals) * 0.12,
            text=f"<b>{zone.replace('_', ' ')}</b>",
            showarrow=False,
            font=dict(size=12, color='#374151', family='Inter'),
            xanchor='center'
        )

        # Total label below zone name
        fig.add_annotation(
            x=x, y=-max(high_vals) * 0.22,
            text=f"Total: {t}",
            showarrow=False,
            font=dict(size=10, color='#9CA3AF', family='Inter'),
            xanchor='center'
        )

    max_y = max(high_vals) if max(high_vals) > 0 else 5

    fig.update_layout(
        height=320,
        margin=dict(t=20, b=60, l=20, r=20),
        paper_bgcolor='white',
        plot_bgcolor='white',
        showlegend=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1,
            font=dict(size=12, color='#374151')
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[0, 8]
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#F3F4F6',
            zeroline=True,
            zerolinecolor='#E5E7EB',
            zerolinewidth=1,
            tickfont=dict(size=10, color='#9CA3AF'),
            range=[-max_y * 0.3, max_y * 1.25]
        )
    )

    return fig