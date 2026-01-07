# Remotion Rendering Expert Skill

## Overview

This skill provides comprehensive expertise in rendering Remotion videos. Master CLI commands, render configurations, codecs, optimization, and cloud rendering.

## Basic Rendering

### CLI Render Command

```bash
# Basic render
npx remotion render src/index.ts MyComposition out/video.mp4

# With specific options
npx remotion render \
  src/index.ts \
  MyComposition \
  out/video.mp4 \
  --props='{"title":"Hello"}' \
  --quality=80 \
  --codec=h264

# List available compositions
npx remotion list-compositions src/index.ts
```

### Programmatic Rendering

```tsx
import { renderMedia, selectComposition } from '@remotion/renderer';
import { bundle } from '@remotion/bundler';

async function renderVideo() {
  // Bundle the Remotion project
  const bundleLocation = await bundle({
    entryPoint: './src/index.ts',
    webpackOverride: (config) => config,
  });

  // Select composition
  const composition = await selectComposition({
    serveUrl: bundleLocation,
    id: 'MyComposition',
    inputProps: {
      title: 'Hello World',
    },
  });

  // Render the video
  await renderMedia({
    composition,
    serveUrl: bundleLocation,
    codec: 'h264',
    outputLocation: './out/video.mp4',
    inputProps: {
      title: 'Hello World',
    },
    onProgress: ({ progress }) => {
      console.log(`Rendering: ${Math.round(progress * 100)}%`);
    },
  });
}
```

## Video Codecs

### Available Codecs

| Codec | Format | Use Case | Quality | File Size |
|-------|--------|----------|---------|-----------|
| `h264` | MP4 | Universal playback, web | Good | Medium |
| `h265` | MP4 | Modern devices, streaming | Better | Small |
| `vp8` | WebM | Web, older browsers | Good | Medium |
| `vp9` | WebM | Web, modern browsers | Better | Small |
| `prores` | MOV | Professional editing | Excellent | Large |
| `gif` | GIF | Social media, loops | Low | Large |

### Codec Configuration

```tsx
// H.264 (Most Compatible)
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',
  crf: 18, // 0-51, lower = better quality
  videoBitrate: '10M', // Or specify bitrate directly
});

// H.265 (Better Compression)
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h265',
  outputLocation: 'video.mp4',
  crf: 23,
  x265Preset: 'medium', // ultrafast, fast, medium, slow, veryslow
});

// ProRes (Professional)
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'prores',
  outputLocation: 'video.mov',
  proResProfile: '4444', // 'proxy', 'lt', 'standard', 'hq', '4444', '4444-xq'
});

// VP9 (Web Optimized)
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'vp9',
  outputLocation: 'video.webm',
  crf: 30,
});

// GIF
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'gif',
  outputLocation: 'animation.gif',
  everyNthFrame: 2, // Skip frames for smaller file
});
```

### Quality Settings

```tsx
// CRF (Constant Rate Factor) Guide
// Lower = Better Quality, Larger File

const CRF_PRESETS = {
  // H.264
  h264: {
    lossless: 0,      // Huge files
    professional: 15, // Very high quality
    high: 18,         // Recommended for most uses
    medium: 23,       // Default, good balance
    low: 28,          // Smaller files
    web: 32,          // Very small, visible quality loss
  },

  // H.265
  h265: {
    professional: 18,
    high: 22,
    medium: 28,
    low: 32,
  },

  // VP9
  vp9: {
    high: 25,
    medium: 30,
    low: 35,
  },
};

// Usage
await renderMedia({
  codec: 'h264',
  crf: CRF_PRESETS.h264.high,
});
```

## Audio Configuration

### Audio Codecs

```tsx
// AAC (Default for MP4)
await renderMedia({
  codec: 'h264',
  audioCodec: 'aac',
  audioBitrate: '192k',
});

// MP3
await renderMedia({
  codec: 'h264',
  audioCodec: 'mp3',
  audioBitrate: '320k',
});

// Opus (for WebM)
await renderMedia({
  codec: 'vp9',
  audioCodec: 'opus',
  audioBitrate: '128k',
});

// PCM (Uncompressed, for ProRes)
await renderMedia({
  codec: 'prores',
  audioCodec: 'pcm-16',
});

// No audio
await renderMedia({
  codec: 'h264',
  muted: true,
});
```

## Render Settings

### Frame Range

```tsx
// Render specific frames
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',
  frameRange: [0, 150], // Render frames 0-150 only
});

// CLI
// npx remotion render src/index.ts MyComp out.mp4 --frames=0-150
```

### Concurrency

```tsx
// Control parallel rendering
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',
  concurrency: 4, // Number of parallel frames
});

// Or percentage of CPU cores
await renderMedia({
  concurrency: '50%',
});

// For memory-intensive renders
await renderMedia({
  concurrency: 1, // Sequential rendering
});
```

### Image Sequence Output

```tsx
// Output as image sequence instead of video
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  imageFormat: 'png', // 'png', 'jpeg', 'none'
  outputLocation: './frames', // Directory
  sequenceFormat: 'png',
});

// Then combine with FFmpeg
// ffmpeg -framerate 30 -i frames/%d.png -c:v libx264 output.mp4
```

## Rendering Stills

### Single Frame Render

```tsx
import { renderStill, selectComposition } from '@remotion/renderer';

async function renderThumbnail() {
  const composition = await selectComposition({
    serveUrl: bundleLocation,
    id: 'MyThumbnail',
  });

  await renderStill({
    composition,
    serveUrl: bundleLocation,
    output: './thumbnail.png',
    imageFormat: 'png', // 'png', 'jpeg', 'pdf'
    frame: 0, // Which frame to render
    scale: 1, // Output scale
  });
}
```

### Still with Transparency

```tsx
await renderStill({
  composition,
  serveUrl: bundleLocation,
  output: './overlay.png',
  imageFormat: 'png',
  // PNG supports transparency automatically
});
```

## Progress Tracking

### Detailed Progress Callbacks

```tsx
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',

  onProgress: ({
    progress,           // 0-1, overall progress
    renderedFrames,     // Frames completed
    encodedFrames,      // Frames encoded
    encodedDoneIn,      // Estimated time to completion
    renderedDoneIn,     // Estimated time for rendering
    stitchStage,        // Current stage
  }) => {
    console.log(`Progress: ${(progress * 100).toFixed(1)}%`);
    console.log(`Rendered: ${renderedFrames}/${composition.durationInFrames}`);
    console.log(`Stage: ${stitchStage}`);
  },

  onStart: ({ frameCount }) => {
    console.log(`Starting render of ${frameCount} frames`);
  },

  onBrowserLog: ({ text, level }) => {
    if (level === 'error') {
      console.error('Browser error:', text);
    }
  },
});
```

### Progress UI Pattern

```tsx
interface RenderProgress {
  phase: 'bundling' | 'rendering' | 'encoding' | 'complete';
  progress: number;
  eta: number | null;
  message: string;
}

async function renderWithProgress(
  onProgress: (progress: RenderProgress) => void
) {
  onProgress({
    phase: 'bundling',
    progress: 0,
    eta: null,
    message: 'Bundling project...',
  });

  const bundleLocation = await bundle({
    entryPoint: './src/index.ts',
    onProgress: (progress) => {
      onProgress({
        phase: 'bundling',
        progress: progress * 0.1, // Bundling is 10% of total
        eta: null,
        message: `Bundling: ${(progress * 100).toFixed(0)}%`,
      });
    },
  });

  const composition = await selectComposition({
    serveUrl: bundleLocation,
    id: 'MyComposition',
  });

  await renderMedia({
    composition,
    serveUrl: bundleLocation,
    codec: 'h264',
    outputLocation: 'video.mp4',
    onProgress: ({ progress, encodedDoneIn, stitchStage }) => {
      onProgress({
        phase: stitchStage === 'encoding' ? 'encoding' : 'rendering',
        progress: 0.1 + progress * 0.9, // Rendering is 90%
        eta: encodedDoneIn,
        message: `${stitchStage}: ${(progress * 100).toFixed(1)}%`,
      });
    },
  });

  onProgress({
    phase: 'complete',
    progress: 1,
    eta: null,
    message: 'Render complete!',
  });
}
```

## Render Optimization

### Performance Tuning

```tsx
// Optimal settings for fast rendering
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',

  // Use more CPU cores
  concurrency: 8,

  // Disable unnecessary features
  disableWebSecurity: true,

  // Lower quality for faster preview
  crf: 28,

  // Skip frames for testing
  everyNthFrame: 1,

  // Timeout for stuck frames
  timeoutInMilliseconds: 30000,

  // Chrome flags for performance
  chromiumOptions: {
    disableWebSecurity: true,
    headless: true,
    gl: 'angle', // Better GPU utilization
  },
});
```

### Memory Management

```tsx
// For memory-intensive compositions
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',

  // Reduce concurrency to lower memory usage
  concurrency: 2,

  // Limit Chrome memory
  chromiumOptions: {
    chromiumFlags: [
      '--max-old-space-size=4096', // Limit Node memory
    ],
  },
});
```

### GPU Acceleration

```tsx
// Enable GPU rendering where available
await renderMedia({
  composition,
  serveUrl: bundleLocation,
  codec: 'h264',
  outputLocation: 'video.mp4',

  chromiumOptions: {
    gl: 'angle', // Use ANGLE for GPU
    // Or 'egl' on Linux with proper drivers
  },

  // Hardware encoding (if available)
  hardwareAcceleration: 'if-possible',
});
```

## Cloud Rendering

### Remotion Lambda Setup

```bash
# Install Lambda package
npm install @remotion/lambda

# Deploy Lambda function
npx remotion lambda functions deploy
```

### Lambda Rendering

```tsx
import {
  renderMediaOnLambda,
  getRenderProgress,
  downloadMedia,
} from '@remotion/lambda';

async function renderOnCloud() {
  const { renderId, bucketName } = await renderMediaOnLambda({
    region: 'us-east-1',
    functionName: 'remotion-render-3-3-0-mem2048mb-disk2048mb-240sec',
    composition: 'MyComposition',
    serveUrl: 'https://my-site.com/bundle-location',
    codec: 'h264',
    inputProps: {
      title: 'Hello',
    },
  });

  // Poll for progress
  let progress = 0;
  while (progress < 1) {
    const status = await getRenderProgress({
      renderId,
      bucketName,
      region: 'us-east-1',
      functionName: 'remotion-render-3-3-0-mem2048mb-disk2048mb-240sec',
    });

    progress = status.overallProgress;
    console.log(`Progress: ${(progress * 100).toFixed(1)}%`);

    if (status.fatalErrorEncountered) {
      throw new Error(status.errors[0].message);
    }

    await new Promise(resolve => setTimeout(resolve, 1000));
  }

  // Download result
  const { outputFile } = await downloadMedia({
    bucketName,
    renderId,
    region: 'us-east-1',
    outPath: './rendered-video.mp4',
  });

  console.log('Saved to:', outputFile);
}
```

### Lambda Cost Optimization

```tsx
// Optimize for cost
const renderConfig = {
  // Use smallest viable memory
  memorySize: 2048, // 2GB minimum for video

  // Set timeout based on video length
  timeoutInSeconds: Math.ceil(composition.durationInFrames / 30) * 2 + 60,

  // Use spot instances when available
  preferLowCost: true,

  // Render in parallel chunks
  framesPerLambda: 30, // Adjust based on composition complexity
};
```

## Render Presets

### Common Render Configurations

```tsx
const RENDER_PRESETS = {
  // YouTube upload
  youtube: {
    codec: 'h264' as const,
    crf: 18,
    audioBitrate: '192k',
    pixelFormat: 'yuv420p',
  },

  // Twitter/Social
  social: {
    codec: 'h264' as const,
    crf: 23,
    audioBitrate: '128k',
    pixelFormat: 'yuv420p',
  },

  // High quality archive
  archive: {
    codec: 'prores' as const,
    proResProfile: 'hq' as const,
    audioCodec: 'pcm-16' as const,
  },

  // Quick preview
  preview: {
    codec: 'h264' as const,
    crf: 32,
    everyNthFrame: 2,
    muted: true,
  },

  // Web/Email
  web: {
    codec: 'h264' as const,
    crf: 28,
    videoBitrate: '2M',
    audioBitrate: '96k',
    pixelFormat: 'yuv420p',
  },

  // GIF for social
  gif: {
    codec: 'gif' as const,
    everyNthFrame: 2,
  },
};

// Usage
await renderMedia({
  ...RENDER_PRESETS.youtube,
  composition,
  serveUrl: bundleLocation,
  outputLocation: 'video.mp4',
});
```

## Error Handling

### Common Render Errors

```tsx
import { renderMedia, RenderInternals } from '@remotion/renderer';

async function safeRender() {
  try {
    await renderMedia({
      composition,
      serveUrl: bundleLocation,
      codec: 'h264',
      outputLocation: 'video.mp4',

      onBrowserLog: ({ text, level }) => {
        if (level === 'error') {
          console.error('Browser error:', text);
        }
      },
    });
  } catch (error) {
    if (error instanceof RenderInternals.SymbolicateableError) {
      // Frame rendering failed
      console.error('Frame error:', error.frame);
      console.error('Stack:', error.stackFrame);
    } else if (error.message.includes('timed out')) {
      // Timeout error
      console.error('Render timed out - increase timeout or reduce complexity');
    } else if (error.message.includes('out of memory')) {
      // Memory error
      console.error('Out of memory - reduce concurrency');
    } else {
      console.error('Render failed:', error);
    }
  }
}
```

### Retry Logic

```tsx
async function renderWithRetry(
  options: RenderMediaOptions,
  maxRetries = 3
) {
  let lastError: Error | null = null;

  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      console.log(`Render attempt ${attempt}/${maxRetries}`);

      await renderMedia({
        ...options,
        // Reduce concurrency on retry
        concurrency: Math.max(1, (options.concurrency || 4) - attempt + 1),
      });

      return; // Success
    } catch (error) {
      lastError = error as Error;
      console.error(`Attempt ${attempt} failed:`, error);

      if (attempt < maxRetries) {
        // Wait before retry
        await new Promise(resolve =>
          setTimeout(resolve, 1000 * Math.pow(2, attempt))
        );
      }
    }
  }

  throw lastError;
}
```

## CLI Reference

### Common CLI Commands

```bash
# Render video
npx remotion render <entry> <comp-id> <output>
npx remotion render src/index.ts MyVideo out/video.mp4

# Render still
npx remotion still <entry> <comp-id> <output>
npx remotion still src/index.ts MyThumbnail out/thumb.png

# List compositions
npx remotion compositions <entry>
npx remotion compositions src/index.ts

# Preview
npx remotion studio
npx remotion preview src/index.ts

# Upgrade Remotion
npx remotion upgrade

# Lambda commands
npx remotion lambda functions deploy
npx remotion lambda sites create
npx remotion lambda render
```

### CLI Options

```bash
# Quality & Codec
--codec=h264          # Video codec
--crf=18              # Quality (0-51)
--quality=80          # JPEG quality for stills
--audio-codec=aac     # Audio codec
--audio-bitrate=192k  # Audio bitrate

# Frames & Duration
--frames=0-100        # Frame range
--every-nth-frame=2   # Skip frames

# Performance
--concurrency=4       # Parallel renders
--timeout=30000       # Timeout per frame

# Output
--overwrite           # Overwrite existing file
--scale=2             # Output scale factor

# Props
--props='{"key":"value"}'  # Input props as JSON

# Debug
--log=verbose         # Verbose logging
--browser-executable  # Custom Chrome path
```

## Best Practices

### 1. Always Test Before Full Render

```bash
# Render first 5 seconds only
npx remotion render src/index.ts MyVideo test.mp4 --frames=0-150
```

### 2. Use Appropriate Quality

```tsx
// Development: Fast preview
const devConfig = { crf: 32, concurrency: 8 };

// Production: High quality
const prodConfig = { crf: 18, concurrency: 4 };
```

### 3. Monitor Resources

```tsx
// Log memory usage
process.on('warning', (warning) => {
  if (warning.name === 'MaxListenersExceededWarning') {
    console.warn('Too many event listeners - potential memory leak');
  }
});
```

### 4. Clean Up After Render

```tsx
import { RenderInternals } from '@remotion/renderer';

// Clean up temporary files
await RenderInternals.deleteDirectory(bundleLocation);
```

## Summary

Key rendering concepts:
1. Choose codec based on use case (h264 for web, prores for editing)
2. Adjust CRF for quality/size tradeoff
3. Use concurrency settings to balance speed and memory
4. Implement progress tracking for user feedback
5. Handle errors gracefully with retry logic
6. Consider Lambda for scalable cloud rendering
7. Always test with preview renders first
8. Use render presets for consistency
