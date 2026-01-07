/**
 * Slideshow Composition
 *
 * Image slideshow with various transition effects.
 * Perfect for photo galleries, presentations, and memorial videos.
 */

import React from 'react';
import {
  AbsoluteFill,
  Img,
  Sequence,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from 'remotion';
import { z } from 'zod';

// Props schema
export const slideshowSchema = z.object({
  images: z.array(z.string().url()).min(1).max(20),
  transitionDuration: z.number().min(10).max(60).default(30),
  transitionType: z.enum(['fade', 'slide', 'zoom', 'wipe']).default('fade'),
  showCaptions: z.boolean().default(false),
  captions: z.array(z.string()).default([]),
});

export type SlideshowProps = z.infer<typeof slideshowSchema>;

// Fade transition
const FadeTransition: React.FC<{
  src: string;
  caption?: string;
  showCaption: boolean;
  isFirst: boolean;
  isLast: boolean;
  transitionDuration: number;
}> = ({ src, caption, showCaption, isFirst, isLast, transitionDuration }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Fade in at start
  const fadeIn = isFirst
    ? 1
    : interpolate(frame, [0, transitionDuration], [0, 1], {
        extrapolateRight: 'clamp',
      });

  // Fade out at end
  const fadeOut = isLast
    ? 1
    : interpolate(
        frame,
        [durationInFrames - transitionDuration, durationInFrames],
        [1, 0],
        { extrapolateLeft: 'clamp' }
      );

  const opacity = Math.min(fadeIn, fadeOut);

  return (
    <AbsoluteFill style={{ opacity }}>
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />
      {showCaption && caption && (
        <CaptionOverlay caption={caption} />
      )}
    </AbsoluteFill>
  );
};

// Slide transition
const SlideTransition: React.FC<{
  src: string;
  caption?: string;
  showCaption: boolean;
  isFirst: boolean;
  direction: 'left' | 'right';
  transitionDuration: number;
}> = ({ src, caption, showCaption, isFirst, direction, transitionDuration }) => {
  const frame = useCurrentFrame();
  const { width, durationInFrames } = useVideoConfig();

  const slideDirection = direction === 'left' ? -1 : 1;

  // Slide in
  const slideIn = isFirst
    ? 0
    : interpolate(frame, [0, transitionDuration], [width * slideDirection, 0], {
        extrapolateRight: 'clamp',
      });

  return (
    <AbsoluteFill style={{ transform: `translateX(${slideIn}px)` }}>
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />
      {showCaption && caption && (
        <CaptionOverlay caption={caption} />
      )}
    </AbsoluteFill>
  );
};

// Zoom transition
const ZoomTransition: React.FC<{
  src: string;
  caption?: string;
  showCaption: boolean;
  transitionDuration: number;
}> = ({ src, caption, showCaption, transitionDuration }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Ken Burns effect - slow zoom
  const zoomProgress = interpolate(frame, [0, durationInFrames], [1, 1.2]);

  // Fade in
  const opacity = interpolate(frame, [0, transitionDuration], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ opacity, overflow: 'hidden' }}>
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoomProgress})`,
        }}
      />
      {showCaption && caption && (
        <CaptionOverlay caption={caption} />
      )}
    </AbsoluteFill>
  );
};

// Wipe transition
const WipeTransition: React.FC<{
  src: string;
  caption?: string;
  showCaption: boolean;
  transitionDuration: number;
}> = ({ src, caption, showCaption, transitionDuration }) => {
  const frame = useCurrentFrame();

  const wipeProgress = interpolate(frame, [0, transitionDuration], [0, 100], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        clipPath: `polygon(0 0, ${wipeProgress}% 0, ${wipeProgress}% 100%, 0 100%)`,
      }}
    >
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />
      {showCaption && caption && (
        <CaptionOverlay caption={caption} />
      )}
    </AbsoluteFill>
  );
};

// Caption overlay
const CaptionOverlay: React.FC<{ caption: string }> = ({ caption }) => {
  const frame = useCurrentFrame();

  const opacity = interpolate(frame, [30, 45], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(transparent 60%, rgba(0,0,0,0.8) 100%)',
        justifyContent: 'flex-end',
        alignItems: 'center',
        padding: 60,
        opacity,
      }}
    >
      <p
        style={{
          color: 'white',
          fontSize: 36,
          fontFamily: 'Arial, sans-serif',
          textAlign: 'center',
          margin: 0,
          textShadow: '0 2px 10px rgba(0,0,0,0.5)',
        }}
      >
        {caption}
      </p>
    </AbsoluteFill>
  );
};

// Main composition
export const Slideshow: React.FC<SlideshowProps> = ({
  images,
  transitionDuration,
  transitionType,
  showCaptions,
  captions,
}) => {
  const { durationInFrames, fps } = useVideoConfig();

  // Calculate duration per image
  const totalImages = images.length;
  const framesPerImage = Math.floor(durationInFrames / totalImages);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      {images.map((src, index) => {
        const fromFrame = index * framesPerImage;
        const caption = captions[index];

        const TransitionComponent = {
          fade: FadeTransition,
          slide: SlideTransition,
          zoom: ZoomTransition,
          wipe: WipeTransition,
        }[transitionType];

        const transitionProps = {
          src,
          caption,
          showCaption: showCaptions,
          transitionDuration,
          isFirst: index === 0,
          isLast: index === totalImages - 1,
          direction: (index % 2 === 0 ? 'left' : 'right') as 'left' | 'right',
        };

        return (
          <Sequence
            key={index}
            from={fromFrame}
            durationInFrames={framesPerImage + transitionDuration}
          >
            <TransitionComponent {...transitionProps} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
