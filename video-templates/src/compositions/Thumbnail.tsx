/**
 * Thumbnail Composition (Still)
 *
 * A static thumbnail generator for videos.
 * Perfect for YouTube thumbnails, social media previews, etc.
 */

import React from 'react';
import { AbsoluteFill } from 'remotion';
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Props schema
export const thumbnailSchema = z.object({
  title: z.string().min(1).max(50),
  subtitle: z.string().max(100).optional(),
  backgroundColor: zColor(),
  textColor: zColor(),
  accentColor: zColor(),
  showGradient: z.boolean().default(true),
  style: z.enum(['modern', 'bold', 'minimal', 'playful']).default('modern'),
});

export type ThumbnailProps = z.infer<typeof thumbnailSchema>;

// Modern style
const ModernStyle: React.FC<ThumbnailProps> = ({
  title,
  subtitle,
  backgroundColor,
  textColor,
  accentColor,
  showGradient,
}) => {
  return (
    <AbsoluteFill
      style={{
        background: showGradient
          ? `linear-gradient(135deg, ${backgroundColor} 0%, ${accentColor}33 100%)`
          : backgroundColor,
        padding: 80,
        justifyContent: 'center',
        alignItems: 'flex-start',
      }}
    >
      {/* Accent bar */}
      <div
        style={{
          width: 8,
          height: 120,
          backgroundColor: accentColor,
          position: 'absolute',
          left: 60,
          top: '50%',
          transform: 'translateY(-50%)',
          borderRadius: 4,
        }}
      />

      {/* Content */}
      <div style={{ marginLeft: 40 }}>
        <h1
          style={{
            fontSize: 90,
            fontWeight: 800,
            fontFamily: 'Arial Black, Arial, sans-serif',
            color: textColor,
            margin: 0,
            lineHeight: 1.1,
            maxWidth: '80%',
          }}
        >
          {title}
        </h1>

        {subtitle && (
          <p
            style={{
              fontSize: 36,
              fontWeight: 400,
              fontFamily: 'Arial, sans-serif',
              color: accentColor,
              margin: 0,
              marginTop: 20,
              letterSpacing: 2,
            }}
          >
            {subtitle}
          </p>
        )}
      </div>

      {/* Decorative circles */}
      <div
        style={{
          position: 'absolute',
          right: -100,
          top: -100,
          width: 400,
          height: 400,
          borderRadius: '50%',
          border: `3px solid ${accentColor}33`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: -50,
          bottom: -50,
          width: 300,
          height: 300,
          borderRadius: '50%',
          backgroundColor: `${accentColor}11`,
        }}
      />
    </AbsoluteFill>
  );
};

// Bold style
const BoldStyle: React.FC<ThumbnailProps> = ({
  title,
  subtitle,
  backgroundColor,
  textColor,
  accentColor,
}) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 60,
      }}
    >
      {/* Background text */}
      <div
        style={{
          position: 'absolute',
          fontSize: 300,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: `${accentColor}11`,
          userSelect: 'none',
        }}
      >
        {title.charAt(0)}
      </div>

      {/* Main content */}
      <div style={{ textAlign: 'center', zIndex: 1 }}>
        <h1
          style={{
            fontSize: 100,
            fontWeight: 900,
            fontFamily: 'Arial Black, Arial, sans-serif',
            color: textColor,
            margin: 0,
            textTransform: 'uppercase',
            letterSpacing: 5,
            textShadow: `4px 4px 0 ${accentColor}`,
          }}
        >
          {title}
        </h1>

        {subtitle && (
          <p
            style={{
              fontSize: 32,
              fontWeight: 600,
              fontFamily: 'Arial, sans-serif',
              color: accentColor,
              margin: 0,
              marginTop: 30,
              padding: '10px 30px',
              backgroundColor: `${accentColor}22`,
              display: 'inline-block',
            }}
          >
            {subtitle}
          </p>
        )}
      </div>
    </AbsoluteFill>
  );
};

// Minimal style
const MinimalStyle: React.FC<ThumbnailProps> = ({
  title,
  subtitle,
  backgroundColor,
  textColor,
  accentColor,
}) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 100,
      }}
    >
      <div style={{ textAlign: 'center' }}>
        <h1
          style={{
            fontSize: 72,
            fontWeight: 300,
            fontFamily: 'Arial, sans-serif',
            color: textColor,
            margin: 0,
            letterSpacing: 8,
            textTransform: 'uppercase',
          }}
        >
          {title}
        </h1>

        <div
          style={{
            width: 60,
            height: 2,
            backgroundColor: accentColor,
            margin: '40px auto',
          }}
        />

        {subtitle && (
          <p
            style={{
              fontSize: 24,
              fontWeight: 400,
              fontFamily: 'Arial, sans-serif',
              color: `${textColor}88`,
              margin: 0,
              letterSpacing: 4,
              textTransform: 'uppercase',
            }}
          >
            {subtitle}
          </p>
        )}
      </div>
    </AbsoluteFill>
  );
};

// Playful style
const PlayfulStyle: React.FC<ThumbnailProps> = ({
  title,
  subtitle,
  backgroundColor,
  textColor,
  accentColor,
}) => {
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(45deg, ${backgroundColor} 0%, ${accentColor}44 50%, ${backgroundColor} 100%)`,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 60,
      }}
    >
      {/* Decorative shapes */}
      <div
        style={{
          position: 'absolute',
          left: 60,
          top: 60,
          width: 80,
          height: 80,
          backgroundColor: accentColor,
          transform: 'rotate(45deg)',
          opacity: 0.3,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: 80,
          bottom: 80,
          width: 60,
          height: 60,
          borderRadius: '50%',
          backgroundColor: accentColor,
          opacity: 0.4,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: 200,
          top: 100,
          width: 40,
          height: 40,
          backgroundColor: textColor,
          opacity: 0.2,
        }}
      />

      {/* Content */}
      <div
        style={{
          textAlign: 'center',
          padding: '40px 60px',
          backgroundColor: `${backgroundColor}ee`,
          borderRadius: 20,
          boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
        }}
      >
        <h1
          style={{
            fontSize: 80,
            fontWeight: 800,
            fontFamily: 'Arial Black, Arial, sans-serif',
            color: textColor,
            margin: 0,
          }}
        >
          {title}
        </h1>

        {subtitle && (
          <p
            style={{
              fontSize: 28,
              fontWeight: 600,
              fontFamily: 'Arial, sans-serif',
              color: accentColor,
              margin: 0,
              marginTop: 15,
            }}
          >
            {subtitle}
          </p>
        )}
      </div>
    </AbsoluteFill>
  );
};

// Main composition
export const Thumbnail: React.FC<ThumbnailProps> = (props) => {
  const StyleComponent = {
    modern: ModernStyle,
    bold: BoldStyle,
    minimal: MinimalStyle,
    playful: PlayfulStyle,
  }[props.style];

  return <StyleComponent {...props} />;
};
