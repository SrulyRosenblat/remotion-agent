/**
 * Text Reveal Composition
 *
 * Animated text reveal with multiple animation styles.
 * Great for quotes, titles, and call-to-actions.
 */

import React from 'react';
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
  Easing,
} from 'remotion';
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Props schema
export const textRevealSchema = z.object({
  text: z.string().min(1).max(200),
  fontFamily: z.string().default('Arial'),
  fontSize: z.number().min(20).max(200).default(80),
  textColor: zColor(),
  backgroundColor: zColor(),
  animationType: z.enum(['fade', 'slide', 'typewriter', 'wave', 'bounce']).default('fade'),
});

export type TextRevealProps = z.infer<typeof textRevealSchema>;

// Fade animation - each character fades in
const FadeAnimation: React.FC<{
  text: string;
  textColor: string;
  fontSize: number;
  fontFamily: string;
}> = ({ text, textColor, fontSize, fontFamily }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const characters = text.split('');
  const STAGGER = 2;

  return (
    <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap' }}>
      {characters.map((char, index) => {
        const delay = index * STAGGER;
        const progress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 15, stiffness: 100 },
        });

        return (
          <span
            key={index}
            style={{
              display: 'inline-block',
              fontSize,
              fontFamily,
              fontWeight: 'bold',
              color: textColor,
              opacity: progress,
              transform: `scale(${interpolate(progress, [0, 1], [0.5, 1])})`,
            }}
          >
            {char === ' ' ? '\u00A0' : char}
          </span>
        );
      })}
    </div>
  );
};

// Slide animation - characters slide up
const SlideAnimation: React.FC<{
  text: string;
  textColor: string;
  fontSize: number;
  fontFamily: string;
}> = ({ text, textColor, fontSize, fontFamily }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const characters = text.split('');
  const STAGGER = 2;

  return (
    <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', overflow: 'hidden' }}>
      {characters.map((char, index) => {
        const delay = index * STAGGER;
        const progress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 12, stiffness: 200 },
        });

        const translateY = interpolate(progress, [0, 1], [fontSize, 0]);
        const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.5, 1]);

        return (
          <span
            key={index}
            style={{
              display: 'inline-block',
              fontSize,
              fontFamily,
              fontWeight: 'bold',
              color: textColor,
              opacity,
              transform: `translateY(${translateY}px)`,
            }}
          >
            {char === ' ' ? '\u00A0' : char}
          </span>
        );
      })}
    </div>
  );
};

// Typewriter animation
const TypewriterAnimation: React.FC<{
  text: string;
  textColor: string;
  fontSize: number;
  fontFamily: string;
}> = ({ text, textColor, fontSize, fontFamily }) => {
  const frame = useCurrentFrame();

  const CHARS_PER_SECOND = 20;
  const charsToShow = Math.floor((frame / 30) * CHARS_PER_SECOND);
  const displayText = text.slice(0, charsToShow);

  // Blinking cursor
  const showCursor = Math.floor(frame / 15) % 2 === 0;

  return (
    <div style={{ textAlign: 'center' }}>
      <span
        style={{
          fontSize,
          fontFamily: `'Courier New', ${fontFamily}, monospace`,
          fontWeight: 'bold',
          color: textColor,
        }}
      >
        {displayText}
        {charsToShow < text.length && showCursor && (
          <span style={{ opacity: 0.8 }}>|</span>
        )}
      </span>
    </div>
  );
};

// Wave animation - characters move in wave pattern
const WaveAnimation: React.FC<{
  text: string;
  textColor: string;
  fontSize: number;
  fontFamily: string;
}> = ({ text, textColor, fontSize, fontFamily }) => {
  const frame = useCurrentFrame();

  const characters = text.split('');
  const WAVE_AMPLITUDE = 20;
  const WAVE_FREQUENCY = 0.3;

  return (
    <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap' }}>
      {characters.map((char, index) => {
        const waveOffset = Math.sin((frame * 0.1) + (index * WAVE_FREQUENCY)) * WAVE_AMPLITUDE;
        const opacity = interpolate(frame, [index * 2, index * 2 + 15], [0, 1], {
          extrapolateRight: 'clamp',
        });

        return (
          <span
            key={index}
            style={{
              display: 'inline-block',
              fontSize,
              fontFamily,
              fontWeight: 'bold',
              color: textColor,
              opacity,
              transform: `translateY(${waveOffset}px)`,
            }}
          >
            {char === ' ' ? '\u00A0' : char}
          </span>
        );
      })}
    </div>
  );
};

// Bounce animation - characters bounce in
const BounceAnimation: React.FC<{
  text: string;
  textColor: string;
  fontSize: number;
  fontFamily: string;
}> = ({ text, textColor, fontSize, fontFamily }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const characters = text.split('');
  const STAGGER = 3;

  return (
    <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap' }}>
      {characters.map((char, index) => {
        const delay = index * STAGGER;
        const progress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 8, stiffness: 200, mass: 0.5 },
        });

        const translateY = interpolate(progress, [0, 1], [-100, 0]);
        const scale = interpolate(progress, [0, 0.5, 1], [0.3, 1.2, 1]);

        return (
          <span
            key={index}
            style={{
              display: 'inline-block',
              fontSize,
              fontFamily,
              fontWeight: 'bold',
              color: textColor,
              opacity: progress > 0 ? 1 : 0,
              transform: `translateY(${translateY}px) scale(${scale})`,
            }}
          >
            {char === ' ' ? '\u00A0' : char}
          </span>
        );
      })}
    </div>
  );
};

// Main composition
export const TextReveal: React.FC<TextRevealProps> = ({
  text,
  fontFamily,
  fontSize,
  textColor,
  backgroundColor,
  animationType,
}) => {
  const AnimationComponent = {
    fade: FadeAnimation,
    slide: SlideAnimation,
    typewriter: TypewriterAnimation,
    wave: WaveAnimation,
    bounce: BounceAnimation,
  }[animationType];

  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 40,
      }}
    >
      <AnimationComponent
        text={text}
        textColor={textColor}
        fontSize={fontSize}
        fontFamily={fontFamily}
      />
    </AbsoluteFill>
  );
};
