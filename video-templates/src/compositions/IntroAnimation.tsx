/**
 * Intro Animation Composition
 *
 * A professional intro animation with animated title, subtitle,
 * and background effects. Perfect for YouTube intros, brand videos, etc.
 */

import React from 'react';
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
  Sequence,
} from 'remotion';
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Props schema
export const introAnimationSchema = z.object({
  title: z.string().min(1).max(50),
  subtitle: z.string().max(100).optional(),
  backgroundColor: zColor(),
  primaryColor: zColor(),
  accentColor: zColor(),
});

export type IntroAnimationProps = z.infer<typeof introAnimationSchema>;

// Background gradient component
const AnimatedBackground: React.FC<{
  backgroundColor: string;
  primaryColor: string;
  accentColor: string;
}> = ({ backgroundColor, primaryColor, accentColor }) => {
  const frame = useCurrentFrame();

  const gradientAngle = interpolate(frame, [0, 300], [0, 360]);

  return (
    <AbsoluteFill
      style={{
        background: `
          linear-gradient(${gradientAngle}deg,
            ${backgroundColor} 0%,
            ${primaryColor}22 50%,
            ${backgroundColor} 100%)
        `,
      }}
    />
  );
};

// Animated circles in background
const BackgroundCircles: React.FC<{ accentColor: string }> = ({ accentColor }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const circles = [
    { x: 0.2, y: 0.3, size: 400, delay: 0 },
    { x: 0.8, y: 0.7, size: 300, delay: 10 },
    { x: 0.5, y: 0.5, size: 500, delay: 20 },
  ];

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {circles.map((circle, i) => {
        const scale = spring({
          frame: frame - circle.delay,
          fps: 30,
          config: { damping: 15, stiffness: 50 },
        });

        const opacity = interpolate(scale, [0, 1], [0, 0.1]);

        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: width * circle.x - circle.size / 2,
              top: height * circle.y - circle.size / 2,
              width: circle.size,
              height: circle.size,
              borderRadius: '50%',
              backgroundColor: accentColor,
              opacity,
              transform: `scale(${scale})`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// Animated title
const AnimatedTitle: React.FC<{ title: string; primaryColor: string }> = ({
  title,
  primaryColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleProgress = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 100 },
  });

  const opacity = interpolate(titleProgress, [0, 1], [0, 1]);
  const translateY = interpolate(titleProgress, [0, 1], [50, 0]);
  const scale = interpolate(titleProgress, [0, 1], [0.8, 1]);

  return (
    <h1
      style={{
        fontSize: 100,
        fontWeight: 'bold',
        fontFamily: 'Arial, sans-serif',
        color: '#ffffff',
        textAlign: 'center',
        margin: 0,
        opacity,
        transform: `translateY(${translateY}px) scale(${scale})`,
        textShadow: `0 0 40px ${primaryColor}`,
      }}
    >
      {title}
    </h1>
  );
};

// Animated subtitle
const AnimatedSubtitle: React.FC<{ subtitle: string; accentColor: string }> = ({
  subtitle,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Delay subtitle animation
  const subtitleProgress = spring({
    frame: frame - 20,
    fps,
    config: { damping: 15, stiffness: 80 },
  });

  const opacity = interpolate(subtitleProgress, [0, 1], [0, 1]);
  const translateY = interpolate(subtitleProgress, [0, 1], [30, 0]);

  return (
    <h2
      style={{
        fontSize: 36,
        fontWeight: 300,
        fontFamily: 'Arial, sans-serif',
        color: accentColor,
        textAlign: 'center',
        margin: 0,
        marginTop: 20,
        opacity,
        transform: `translateY(${translateY}px)`,
        letterSpacing: 4,
        textTransform: 'uppercase',
      }}
    >
      {subtitle}
    </h2>
  );
};

// Decorative line
const DecorativeLine: React.FC<{ accentColor: string }> = ({ accentColor }) => {
  const frame = useCurrentFrame();

  const lineWidth = interpolate(frame, [30, 60], [0, 200], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const opacity = interpolate(frame, [30, 45], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        width: lineWidth,
        height: 3,
        backgroundColor: accentColor,
        margin: '30px auto',
        opacity,
        borderRadius: 2,
        boxShadow: `0 0 10px ${accentColor}`,
      }}
    />
  );
};

// Main composition
export const IntroAnimation: React.FC<IntroAnimationProps> = ({
  title,
  subtitle,
  backgroundColor,
  primaryColor,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Fade out at the end
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 30, durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ backgroundColor }}>
      {/* Animated background */}
      <AnimatedBackground
        backgroundColor={backgroundColor}
        primaryColor={primaryColor}
        accentColor={accentColor}
      />

      {/* Background circles */}
      <Sequence from={0}>
        <BackgroundCircles accentColor={accentColor} />
      </Sequence>

      {/* Main content */}
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          opacity: fadeOut,
        }}
      >
        <div style={{ textAlign: 'center' }}>
          <Sequence from={10}>
            <AnimatedTitle title={title} primaryColor={primaryColor} />
          </Sequence>

          <Sequence from={30}>
            <DecorativeLine accentColor={accentColor} />
          </Sequence>

          {subtitle && (
            <Sequence from={40}>
              <AnimatedSubtitle subtitle={subtitle} accentColor={accentColor} />
            </Sequence>
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
