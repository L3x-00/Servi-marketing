import React from 'react';
import { AbsoluteFill } from 'remotion';
import { CHARACTERS } from '../p1/Character';
import { RigCharacter, type RigPose } from './rig';

/** Sonda temporal: variantes numéricas para fijar dos gestos. */
const PROBES: { label: string; pose: RigPose }[] = [
  { label: 'chest A', pose: { armR: 45, elbowR: 140, handR: 20 } },
  { label: 'chest B', pose: { armR: 20, elbowR: 120 } },
  { label: 'chest C', pose: { armR: 70, elbowR: 155, handR: -10 } },
  { label: 'phone A', pose: { armL: 14, armR: 14, elbowL: 70, elbowR: 70, handL: 40, handR: 40 } },
  { label: 'phone B', pose: { armL: 24, armR: 24, elbowL: 95, elbowR: 95, handL: -35, handR: -35 } },
  { label: 'phone C', pose: { armL: 34, armR: 34, elbowL: 110, elbowR: 110, handL: -60, handR: -60 } },
  { label: 'hold A', pose: { armL: 12, armR: 30, elbowL: 84, elbowR: 96, handL: 30, handR: -20 } },
  { label: 'hold B', pose: { armL: 18, armR: 46, elbowL: 96, elbowR: 120, handL: 20, handR: -40 } }
];

export const RigDebug: React.FC = () => (
  <AbsoluteFill style={{ background: '#1A1309' }}>
    {PROBES.map((probe, i) => (
      <div
        key={probe.label}
        style={{
          position: 'absolute',
          left: (i % 4) * 270,
          top: Math.floor(i / 4) * 560,
          width: 270,
          height: 560,
          borderRight: '1px solid #2A2118',
          borderBottom: '1px solid #2A2118'
        }}
      >
        <div style={{ position: 'absolute', left: 6, top: 4, color: '#FFD166', fontSize: 20, fontFamily: 'monospace' }}>
          {probe.label}
        </div>
        <RigCharacter spec={CHARACTERS.gastronomia} size={250} pose={probe.pose} seed={0} />
      </div>
    ))}
  </AbsoluteFill>
);
