import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { colors, fonts, weights } from '../brand/tokens';
import { EASE_OUT, range } from '../lib/motion';

export type RouteNode = {
  /** Coordenadas dentro del lienzo de 1080 x 1920. */
  x: number;
  y: number;
  label: string;
  side: 'left' | 'right';
  /** Punto del recorrido (0..1) en el que aparece. */
  at: number;
};

type Props = {
  path: string;
  nodes: RouteNode[];
  startFrame: number;
  endFrame: number;
  color?: string;
  nodeColor?: string;
  labelColor?: string;
  labelSize?: number;
  strokeWidth?: number;
  /** Frame a partir del cual todo el recorrido se desvanece. */
  fadeOutFrame?: number;
};

/**
 * Recorrido dibujado con SVG.
 *
 * El trazo se revela con stroke-dashoffset controlado por frame. No es un mapa:
 * es una línea gráfica que ordena categorías, sin implicar cobertura geográfica.
 */
export const RoutePath: React.FC<Props> = ({
  path,
  nodes,
  startFrame,
  endFrame,
  color = colors.orange,
  nodeColor = colors.amber,
  labelColor = colors.cream,
  labelSize = 30,
  strokeWidth = 4,
  fadeOutFrame
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = range({ frame, input: [startFrame, endFrame], output: [0, 1] });
  const globalOpacity =
    fadeOutFrame === undefined
      ? 1
      : range({ frame, input: [fadeOutFrame, fadeOutFrame + Math.round(0.5 * fps)], output: [1, 0], easing: EASE_OUT });

  return (
    <div style={{ position: 'absolute', inset: 0, opacity: globalOpacity, pointerEvents: 'none' }}>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0 }}>
        <path
          d={path}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray="1"
          pathLength={1}
          strokeDashoffset={1 - progress}
        />
        <path
          d={path}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth * 6}
          strokeLinecap="round"
          strokeDasharray="1"
          pathLength={1}
          strokeDashoffset={1 - progress}
          opacity={0.14}
        />
      </svg>

      {nodes.map((node) => {
        const appearAt = startFrame + Math.round((endFrame - startFrame) * node.at);
        const appear = range({ frame, input: [appearAt - 4, appearAt + 10], output: [0, 1], easing: EASE_OUT });
        const pulse = interpolate(frame, [appearAt, appearAt + 16, appearAt + 34], [0, 1, 0.35], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp'
        });
        const labelOpacity = range({ frame, input: [appearAt + 2, appearAt + 18], output: [0, 1], easing: EASE_OUT });
        const labelShift = range({ frame, input: [appearAt + 2, appearAt + 20], output: [16, 0], easing: EASE_OUT });

        return (
          <React.Fragment key={`${node.label}-${node.x}-${node.y}`}>
            <div
              style={{
                position: 'absolute',
                left: node.x,
                top: node.y,
                width: 22,
                height: 22,
                marginLeft: -11,
                marginTop: -11,
                borderRadius: '50%',
                backgroundColor: nodeColor,
                boxShadow: `0 0 ${18 + pulse * 46}px ${nodeColor}`,
                opacity: appear,
                transform: `scale(${0.4 + appear * 0.6})`
              }}
            />
            <div
              style={{
                position: 'absolute',
                left: node.side === 'right' ? node.x + 34 : undefined,
                right: node.side === 'left' ? 1080 - node.x + 34 : undefined,
                top: node.y - labelSize * 0.85,
                fontFamily: fonts.body,
                fontSize: labelSize,
                fontWeight: weights.semibold,
                letterSpacing: labelSize * 0.14,
                textTransform: 'uppercase',
                color: labelColor,
                opacity: labelOpacity,
                transform: `translateX(${node.side === 'right' ? labelShift : -labelShift}px)`,
                whiteSpace: 'nowrap'
              }}
            >
              {node.label}
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};
