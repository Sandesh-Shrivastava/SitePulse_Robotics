import React from 'react';

function SiteMap({ robots, selectedId, onSelect }) {
  // Site dimensions (100m x 80m)
  const width = 1000;
  const height = 800;

  return (
    <svg 
      viewBox={`0 0 ${width} ${height}`} 
      className="site-map-svg"
      xmlns="http://www.w3.org/2000/svg"
    >
      {/* Grid Lines */}
      <defs>
        <pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse">
          <path d="M 100 0 L 0 0 0 100" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#grid)" />

      {/* Charging Station Area */}
      <rect 
        x={800} y={100} width={100} height={100} 
        fill="rgba(255, 202, 40, 0.05)" 
        stroke="rgba(255, 202, 40, 0.2)" 
        strokeDasharray="5,5" 
      />
      <text x={805} y={90} fill="var(--yellow)" fontSize="12" className="mono">CHARGING ZONE</text>

      {/* Construction Zones */}
      <rect 
        x={100} y={400} width={300} height={300} 
        fill="rgba(0, 212, 255, 0.02)" 
        stroke="rgba(0, 212, 255, 0.1)" 
      />
      <text x={105} y={390} fill="var(--text-muted)" fontSize="12" className="mono">ZONE A - FOUNDATION</text>

      {/* Robots */}
      {robots.map((robot) => {
        const x = (robot.pos_x || 0) * 10;
        const y = (robot.pos_y || 0) * 10;
        const isSelected = selectedId === robot.id;
        const color = robot.status === 'FAULT' ? 'var(--red)' : 
                      robot.status === 'CHARGING' ? 'var(--yellow)' : 
                      robot.status === 'WORKING' ? 'var(--green)' : 
                      'var(--accent)';

        return (
          <g 
            key={robot.id} 
            className="robot-marker" 
            style={{ cursor: 'pointer' }}
            onClick={() => onSelect(robot.id)}
          >
            {/* Selection Ring */}
            {isSelected && (
              <circle cx={x} cy={y} r={25} fill="none" stroke={color} strokeWidth="2" strokeDasharray="4,2">
                <animateTransform 
                  attributeName="transform" 
                  type="rotate" 
                  from={`0 ${x} ${y}`} 
                  to={`360 ${x} ${y}`} 
                  dur="10s" 
                  repeatCount="indefinite" 
                />
              </circle>
            )}

            {/* Robot Base */}
            <circle 
              cx={x} cy={y} r={12} 
              fill={robot.status === 'OFFLINE' ? 'var(--text-muted)' : 'var(--bg-800)'} 
              stroke={color} 
              strokeWidth="3" 
            />
            
            {/* Heading Indicator */}
            <line 
              x1={x} y1={y} 
              x2={x + 15 * Math.cos((robot.heading_deg - 90) * (Math.PI / 180))} 
              y2={y + 15 * Math.sin((robot.heading_deg - 90) * (Math.PI / 180))} 
              stroke={color} 
              strokeWidth="3" 
              strokeLinecap="round"
            />

            {/* Label */}
            <text 
              x={x} y={y + 30} 
              textAnchor="middle" 
              fill={isSelected ? 'var(--text-primary)' : 'var(--text-secondary)'} 
              fontSize="12" 
              fontWeight={isSelected ? '700' : '500'}
              className="mono"
            >
              {robot.id}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export default SiteMap;
