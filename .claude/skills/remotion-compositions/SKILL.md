# Remotion Compositions Expert Skill

## Overview

This skill provides comprehensive expertise in creating Remotion video compositions. Remotion is a framework for creating videos programmatically using React and TypeScript.

## Core Concepts

### What is a Composition?

A **Composition** is the fundamental building block in Remotion. It represents a video template that:
- Has a defined duration (in frames)
- Has specific dimensions (width × height)
- Has a frame rate (fps)
- Can accept props for dynamic content
- Is renderable to video files (MP4, WebM, etc.)

### Composition Structure

```tsx
import { Composition } from 'remotion';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MyVideo"                    // Unique identifier
        component={MyVideoComponent}    // React component to render
        durationInFrames={300}          // 10 seconds at 30fps
        fps={30}                        // Frames per second
        width={1920}                    // Video width
        height={1080}                   // Video height
        defaultProps={{                 // Default prop values
          title: "Hello World",
          backgroundColor: "#000000"
        }}
      />
    </>
  );
};
```

### Common Resolutions

| Name | Width | Height | Aspect Ratio | Use Case |
|------|-------|--------|--------------|----------|
| 1080p (Full HD) | 1920 | 1080 | 16:9 | YouTube, standard video |
| 720p (HD) | 1280 | 720 | 16:9 | Web, lower bandwidth |
| 4K (UHD) | 3840 | 2160 | 16:9 | High quality, large screens |
| Instagram Square | 1080 | 1080 | 1:1 | Instagram posts |
| Instagram Story | 1080 | 1920 | 9:16 | Instagram/TikTok stories |
| Twitter Video | 1280 | 720 | 16:9 | Twitter posts |

### Frame Rate Guidelines

| FPS | Use Case |
|-----|----------|
| 24 | Cinematic feel, film-like |
| 25 | PAL standard (Europe) |
| 30 | Standard web video, smooth |
| 60 | Gaming content, ultra smooth |

## Creating Compositions

### Basic Composition Pattern

```tsx
// src/compositions/BasicComposition.tsx
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';

interface BasicCompositionProps {
  title: string;
  subtitle?: string;
  backgroundColor: string;
  textColor: string;
}

export const BasicComposition: React.FC<BasicCompositionProps> = ({
  title,
  subtitle,
  backgroundColor,
  textColor,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames, width, height } = useVideoConfig();

  // Calculate progress (0 to 1)
  const progress = frame / durationInFrames;

  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      <h1
        style={{
          color: textColor,
          fontSize: 80,
          fontFamily: 'Arial, sans-serif',
          opacity: Math.min(1, frame / 30), // Fade in over 1 second
        }}
      >
        {title}
      </h1>
      {subtitle && (
        <h2
          style={{
            color: textColor,
            fontSize: 40,
            opacity: Math.max(0, (frame - 30) / 30), // Delayed fade in
          }}
        >
          {subtitle}
        </h2>
      )}
    </AbsoluteFill>
  );
};
```

### Multi-Scene Composition

```tsx
// src/compositions/MultiSceneComposition.tsx
import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame } from 'remotion';

interface SceneProps {
  content: string;
  backgroundColor: string;
}

const Scene: React.FC<SceneProps> = ({ content, backgroundColor }) => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ backgroundColor, justifyContent: 'center', alignItems: 'center' }}>
      <h1 style={{ color: 'white', fontSize: 60 }}>{content}</h1>
    </AbsoluteFill>
  );
};

interface MultiSceneProps {
  scenes: Array<{
    content: string;
    backgroundColor: string;
    durationFrames: number;
  }>;
}

export const MultiSceneComposition: React.FC<MultiSceneProps> = ({ scenes }) => {
  let currentFrame = 0;

  return (
    <AbsoluteFill>
      {scenes.map((scene, index) => {
        const fromFrame = currentFrame;
        currentFrame += scene.durationFrames;

        return (
          <Sequence
            key={index}
            from={fromFrame}
            durationInFrames={scene.durationFrames}
          >
            <Scene
              content={scene.content}
              backgroundColor={scene.backgroundColor}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
```

## Prop Types and Validation

### Using Zod for Props Validation

```tsx
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Define schema for composition props
export const myCompositionSchema = z.object({
  title: z.string().min(1).max(100),
  backgroundColor: zColor(),
  duration: z.number().min(1).max(600),
  showLogo: z.boolean().default(true),
  logoPosition: z.enum(['top-left', 'top-right', 'bottom-left', 'bottom-right']),
  items: z.array(z.object({
    text: z.string(),
    color: zColor(),
  })).min(1).max(10),
});

// Type inference
export type MyCompositionProps = z.infer<typeof myCompositionSchema>;
```

### Registering Compositions with Schema

```tsx
import { Composition } from 'remotion';
import { MyComposition, myCompositionSchema, MyCompositionProps } from './MyComposition';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition<MyCompositionProps>
      id="MyComposition"
      component={MyComposition}
      durationInFrames={300}
      fps={30}
      width={1920}
      height={1080}
      schema={myCompositionSchema}
      defaultProps={{
        title: "Default Title",
        backgroundColor: "#000000",
        duration: 10,
        showLogo: true,
        logoPosition: 'top-right',
        items: [{ text: "Item 1", color: "#ffffff" }],
      }}
    />
  );
};
```

## Dynamic Duration Compositions

### Calculate Duration from Props

```tsx
import { Composition } from 'remotion';

// Calculate duration based on content
const calculateDuration = (props: VideoProps): number => {
  const INTRO_DURATION = 90; // 3 seconds at 30fps
  const OUTRO_DURATION = 60; // 2 seconds
  const PER_ITEM_DURATION = 60; // 2 seconds per item

  return INTRO_DURATION + (props.items.length * PER_ITEM_DURATION) + OUTRO_DURATION;
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="DynamicVideo"
      component={DynamicVideoComponent}
      fps={30}
      width={1920}
      height={1080}
      calculateMetadata={async ({ props }) => {
        return {
          durationInFrames: calculateDuration(props),
          props,
        };
      }}
      defaultProps={{
        items: ['Item 1', 'Item 2', 'Item 3'],
      }}
    />
  );
};
```

## Still Images

### Creating Still Compositions

```tsx
import { Still } from 'remotion';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Video composition */}
      <Composition
        id="MyVideo"
        component={MyVideoComponent}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
      />

      {/* Thumbnail/Still image */}
      <Still
        id="MyThumbnail"
        component={ThumbnailComponent}
        width={1920}
        height={1080}
        defaultProps={{
          title: "Video Thumbnail",
        }}
      />
    </>
  );
};
```

## Folder Organization

### Recommended Structure

```
src/
├── compositions/
│   ├── index.ts           # Export all compositions
│   ├── Intro/
│   │   ├── index.tsx      # Main composition
│   │   ├── schema.ts      # Props schema
│   │   └── styles.ts      # Styling constants
│   ├── MainContent/
│   │   ├── index.tsx
│   │   ├── schema.ts
│   │   └── components/    # Sub-components
│   └── Outro/
│       ├── index.tsx
│       └── schema.ts
├── components/
│   ├── common/            # Shared components
│   │   ├── Logo.tsx
│   │   ├── TransitionOverlay.tsx
│   │   └── TextAnimation.tsx
│   └── ui/
│       ├── Button.tsx
│       └── Card.tsx
├── hooks/
│   ├── useAnimation.ts
│   ├── useAudioSync.ts
│   └── useVideoData.ts
├── utils/
│   ├── colors.ts
│   ├── timing.ts
│   └── interpolations.ts
├── assets/
│   ├── fonts/
│   ├── images/
│   └── audio/
└── Root.tsx               # RemotionRoot registration
```

## Best Practices

### 1. Always Define Types

```tsx
// Good: Explicit types
interface VideoProps {
  title: string;
  items: string[];
}

export const MyVideo: React.FC<VideoProps> = ({ title, items }) => {
  // ...
};

// Bad: Any or implicit types
export const MyVideo = (props: any) => {
  // ...
};
```

### 2. Use Sequences for Timing

```tsx
// Good: Clear timing with Sequences
<Sequence from={0} durationInFrames={90}>
  <IntroScene />
</Sequence>
<Sequence from={90} durationInFrames={120}>
  <MainContent />
</Sequence>

// Bad: Manual frame calculations everywhere
const frame = useCurrentFrame();
if (frame < 90) return <IntroScene />;
if (frame < 210) return <MainContent />;
```

### 3. Extract Reusable Components

```tsx
// Good: Reusable FadeIn component
const FadeIn: React.FC<{ children: React.ReactNode; delay?: number }> = ({
  children,
  delay = 0,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame - delay, [0, 30], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return <div style={{ opacity }}>{children}</div>;
};

// Usage
<FadeIn delay={30}>
  <Title>Hello</Title>
</FadeIn>
```

### 4. Use Constants for Magic Numbers

```tsx
// Good: Named constants
const TIMING = {
  INTRO_DURATION: 90,
  FADE_DURATION: 30,
  SCENE_DURATION: 150,
};

<Sequence from={0} durationInFrames={TIMING.INTRO_DURATION}>
  <IntroScene fadeDuration={TIMING.FADE_DURATION} />
</Sequence>

// Bad: Magic numbers
<Sequence from={0} durationInFrames={90}>
  <IntroScene fadeDuration={30} />
</Sequence>
```

## Common Patterns

### Template-Based Composition

```tsx
// Generic template that works with any content
interface TemplateProps<T> {
  data: T[];
  renderItem: (item: T, index: number) => React.ReactNode;
  itemDuration: number;
}

export function SlideShowTemplate<T>({
  data,
  renderItem,
  itemDuration,
}: TemplateProps<T>) {
  return (
    <AbsoluteFill>
      {data.map((item, index) => (
        <Sequence
          key={index}
          from={index * itemDuration}
          durationInFrames={itemDuration}
        >
          {renderItem(item, index)}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}
```

### Data-Driven Compositions

```tsx
// Fetch data and render based on it
export const DataDrivenComposition: React.FC<{ dataUrl: string }> = ({ dataUrl }) => {
  const [data] = useState<VideoData | null>(null);

  // Use delayRender for async data
  const [handle] = useState(() => delayRender());

  useEffect(() => {
    fetch(dataUrl)
      .then(res => res.json())
      .then(json => {
        setData(json);
        continueRender(handle);
      });
  }, [dataUrl, handle]);

  if (!data) {
    return null;
  }

  return (
    <AbsoluteFill>
      {/* Render based on fetched data */}
    </AbsoluteFill>
  );
};
```

## Error Handling

### Common Composition Errors

1. **Duration mismatch**: Ensure child Sequences don't exceed composition duration
2. **Missing props**: Always provide defaultProps or handle undefined
3. **Type errors**: Use TypeScript strict mode
4. **Performance issues**: Avoid heavy computations in render

```tsx
// Safe composition with error boundaries
import { ErrorBoundary } from 'react-error-boundary';

const SafeComposition: React.FC<Props> = (props) => {
  return (
    <ErrorBoundary fallback={<ErrorFallback />}>
      <ActualComposition {...props} />
    </ErrorBoundary>
  );
};
```

## Summary

When creating Remotion compositions:
1. Define clear prop types with validation
2. Use Sequences for timing control
3. Extract reusable components
4. Follow the recommended folder structure
5. Use constants for timing values
6. Handle async data with delayRender/continueRender
7. Always test with `remotion preview` before rendering
