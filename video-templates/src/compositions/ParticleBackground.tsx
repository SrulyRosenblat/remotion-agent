/**
 * Particle Background Composition
 *
 * Animated particle system for backgrounds and overlays.
 * Can be used as a standalone video or overlaid on other content.
 */

import React, { useMemo } from 'react';
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
} from 'remotion';
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Props schema
export const particleBackgroundSchema = z.object({
  particleCount: z.number().min(10).max(500).default(100),
  particleColor: zColor(),
  backgroundColor: zColor(),
  speed: z.number().min(0.1).max(5).default(1),
  size: z.number().min(1).max(20).default(4),
  connectParticles: z.boolean().default(true),
});

export type ParticleBackgroundProps = z.infer<typeof particleBackgroundSchema>;

interface Particle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
}

// Generate deterministic particles
const generateParticles = (
  count: number,
  width: number,
  height: number,
  baseSize: number,
  speed: number
): Particle[] => {
  return Array.from({ length: count }, (_, i) => {
    // Use deterministic pseudo-random based on index
    const seed = i * 12345;
    const random = (offset: number) => {
      const x = Math.sin(seed + offset) * 10000;
      return x - Math.floor(x);
    };

    return {
      id: i,
      x: random(1) * width,
      y: random(2) * height,
      vx: (random(3) - 0.5) * speed * 2,
      vy: (random(4) - 0.5) * speed * 2,
      size: baseSize * (0.5 + random(5) * 0.5),
    };
  });
};

// Calculate particle position at a given frame
const getParticlePosition = (
  particle: Particle,
  frame: number,
  width: number,
  height: number
): { x: number; y: number } => {
  let x = particle.x + particle.vx * frame;
  let y = particle.y + particle.vy * frame;

  // Wrap around edges
  x = ((x % width) + width) % width;
  y = ((y % height) + height) % height;

  return { x, y };
};

// Calculate distance between two points
const distance = (x1: number, y1: number, x2: number, y2: number): number => {
  return Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2);
};

// Particle component
const ParticleElement: React.FC<{
  x: number;
  y: number;
  size: number;
  color: string;
}> = ({ x, y, size, color }) => {
  return (
    <circle
      cx={x}
      cy={y}
      r={size / 2}
      fill={color}
      style={{
        filter: 'blur(0.5px)',
      }}
    />
  );
};

// Connection line component
const ConnectionLine: React.FC<{
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  opacity: number;
  color: string;
}> = ({ x1, y1, x2, y2, opacity, color }) => {
  return (
    <line
      x1={x1}
      y1={y1}
      x2={x2}
      y2={y2}
      stroke={color}
      strokeWidth={0.5}
      opacity={opacity}
    />
  );
};

// Main composition
export const ParticleBackground: React.FC<ParticleBackgroundProps> = ({
  particleCount,
  particleColor,
  backgroundColor,
  speed,
  size,
  connectParticles,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Generate particles once
  const particles = useMemo(
    () => generateParticles(particleCount, width, height, size, speed),
    [particleCount, width, height, size, speed]
  );

  // Calculate current positions
  const positions = useMemo(() => {
    return particles.map((particle) =>
      getParticlePosition(particle, frame, width, height)
    );
  }, [particles, frame, width, height]);

  // Calculate connections
  const connections = useMemo(() => {
    if (!connectParticles) return [];

    const maxDistance = 150;
    const lines: Array<{
      x1: number;
      y1: number;
      x2: number;
      y2: number;
      opacity: number;
    }> = [];

    for (let i = 0; i < positions.length; i++) {
      for (let j = i + 1; j < positions.length; j++) {
        const dist = distance(
          positions[i].x,
          positions[i].y,
          positions[j].x,
          positions[j].y
        );

        if (dist < maxDistance) {
          lines.push({
            x1: positions[i].x,
            y1: positions[i].y,
            x2: positions[j].x,
            y2: positions[j].y,
            opacity: 1 - dist / maxDistance,
          });
        }
      }
    }

    return lines;
  }, [positions, connectParticles]);

  // Ambient animation
  const ambientPulse = 1 + Math.sin(frame * 0.02) * 0.1;

  return (
    <AbsoluteFill style={{ backgroundColor }}>
      <svg width={width} height={height}>
        {/* Gradient for glow effect */}
        <defs>
          <radialGradient id="particleGlow">
            <stop offset="0%" stopColor={particleColor} stopOpacity="1" />
            <stop offset="100%" stopColor={particleColor} stopOpacity="0" />
          </radialGradient>
        </defs>

        {/* Connection lines */}
        {connections.map((line, i) => (
          <ConnectionLine
            key={`line-${i}`}
            {...line}
            color={particleColor}
          />
        ))}

        {/* Particles */}
        {particles.map((particle, i) => (
          <ParticleElement
            key={particle.id}
            x={positions[i].x}
            y={positions[i].y}
            size={particle.size * ambientPulse}
            color={particleColor}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
