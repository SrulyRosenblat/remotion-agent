# Remotion Performance Expert Skill

## Overview

This skill provides comprehensive expertise in optimizing Remotion video performance. Master offthreading, caching, asset optimization, and render performance tuning.

## Performance Fundamentals

### Understanding Remotion's Rendering Model

```
Remotion renders each frame independently:
1. Browser renders React component at frame N
2. Screenshot captured as PNG
3. FFmpeg encodes frame into video
4. Process repeats for all frames

Key insight: Each frame must render quickly (target <100ms)
```

### Performance Profiling

```tsx
// Add performance timing to compositions
const PerformanceMonitor: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const frame = useCurrentFrame();

  useEffect(() => {
    const start = performance.now();

    return () => {
      const end = performance.now();
      if (end - start > 100) {
        console.warn(`Frame ${frame} took ${(end - start).toFixed(0)}ms`);
      }
    };
  }, [frame]);

  return <>{children}</>;
};
```

## Offthreading

### What is Offthreading?

Offthreading moves expensive calculations to a separate thread, preventing render blocking.

### Using @remotion/media-utils

```tsx
import { getVideoMetadata, getAudioDurationInSeconds } from '@remotion/media-utils';

// Get video metadata without blocking render
const VideoPlayer: React.FC<{ src: string }> = ({ src }) => {
  const [metadata, setMetadata] = useState<VideoMetadata | null>(null);
  const [handle] = useState(() => delayRender('Loading video metadata'));

  useEffect(() => {
    getVideoMetadata(src)
      .then((data) => {
        setMetadata(data);
        continueRender(handle);
      })
      .catch((err) => {
        console.error(err);
        continueRender(handle);
      });
  }, [src, handle]);

  if (!metadata) return null;

  return (
    <Video
      src={src}
      width={metadata.width}
      height={metadata.height}
    />
  );
};
```

### Offthread Video Processing

```tsx
import { OffthreadVideo } from '@remotion/video';

// Use OffthreadVideo instead of Video for better performance
const HighPerformanceVideo: React.FC<{ src: string }> = ({ src }) => {
  return (
    <OffthreadVideo
      src={src}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
      }}
    />
  );
};

// OffthreadVideo benefits:
// - Decodes video frames in separate process
// - Doesn't block main thread
// - Essential for multiple videos
```

### Custom Offthread Calculations

```tsx
import { delayRender, continueRender } from 'remotion';

// Heavy calculation that should be offloaded
const HeavyCalculationComponent: React.FC = () => {
  const [result, setResult] = useState<number[] | null>(null);
  const [handle] = useState(() =>
    delayRender('Calculating complex data')
  );

  useEffect(() => {
    // Use Web Worker for heavy calculations
    const worker = new Worker('/workers/heavy-calc.js');

    worker.postMessage({ type: 'calculate', data: inputData });

    worker.onmessage = (event) => {
      setResult(event.data);
      continueRender(handle);
    };

    return () => worker.terminate();
  }, [handle]);

  if (!result) return null;

  return <Visualization data={result} />;
};
```

### Web Worker Pattern

```tsx
// workers/heavy-calc.js
self.onmessage = (event) => {
  const { type, data } = event.data;

  if (type === 'calculate') {
    // Heavy calculation here
    const result = performExpensiveCalculation(data);
    self.postMessage(result);
  }
};

// In component
const useWebWorker = (workerPath: string) => {
  const workerRef = useRef<Worker | null>(null);

  useEffect(() => {
    workerRef.current = new Worker(workerPath);
    return () => workerRef.current?.terminate();
  }, [workerPath]);

  const postMessage = useCallback((message: any) => {
    return new Promise((resolve) => {
      if (!workerRef.current) return;

      workerRef.current.onmessage = (e) => resolve(e.data);
      workerRef.current.postMessage(message);
    });
  }, []);

  return { postMessage };
};
```

## Asset Optimization

### Image Optimization

```tsx
// Pre-optimize images before using in Remotion
// Use appropriate formats and sizes

// Good: Optimized for video dimensions
<Img
  src={staticFile('optimized-1920x1080.jpg')}
  style={{ width: '100%', height: '100%' }}
/>

// Bad: Using 4K image for 1080p video
<Img
  src={staticFile('original-4k.jpg')}
  style={{ width: '100%', height: '100%' }}
/>
```

### Image Optimization Script

```bash
# Optimize images for Remotion
# Install: npm install sharp

# optimize-images.js
const sharp = require('sharp');
const fs = require('fs');
const path = require('path');

async function optimizeImages(inputDir, outputDir, maxWidth = 1920) {
  const files = fs.readdirSync(inputDir);

  for (const file of files) {
    if (!/\.(jpg|jpeg|png)$/i.test(file)) continue;

    const inputPath = path.join(inputDir, file);
    const outputPath = path.join(outputDir, file);

    await sharp(inputPath)
      .resize(maxWidth, null, { withoutEnlargement: true })
      .jpeg({ quality: 85 })
      .toFile(outputPath);

    console.log(`Optimized: ${file}`);
  }
}

optimizeImages('./assets/raw', './public/images');
```

### Video Asset Optimization

```bash
# Pre-process video files for optimal Remotion performance

# Convert to web-friendly format
ffmpeg -i input.mov -c:v libx264 -crf 23 -preset fast output.mp4

# Reduce resolution for faster processing
ffmpeg -i input.mp4 -vf scale=1280:720 output-720p.mp4

# Extract audio separately (if only audio needed)
ffmpeg -i video.mp4 -vn -acodec copy audio.aac

# Create optimized proxy for editing
ffmpeg -i high-res.mp4 -vf scale=640:360 -crf 28 proxy.mp4
```

### Font Optimization

```tsx
import { staticFile } from 'remotion';

// Preload fonts to prevent render delays
const FontLoader: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [fontsLoaded, setFontsLoaded] = useState(false);
  const [handle] = useState(() => delayRender('Loading fonts'));

  useEffect(() => {
    const loadFonts = async () => {
      // Load fonts using FontFace API
      const font = new FontFace(
        'CustomFont',
        `url(${staticFile('fonts/custom-font.woff2')})`
      );

      await font.load();
      document.fonts.add(font);

      setFontsLoaded(true);
      continueRender(handle);
    };

    loadFonts();
  }, [handle]);

  if (!fontsLoaded) return null;

  return <>{children}</>;
};

// Or use CSS @font-face with subset fonts
// Only include characters you need
```

## Caching Strategies

### Static Asset Caching

```tsx
import { prefetch, staticFile } from 'remotion';

// Prefetch assets before they're needed
const PrefetchedComposition: React.FC = () => {
  const [assetsReady, setAssetsReady] = useState(false);
  const [handle] = useState(() => delayRender('Prefetching assets'));

  useEffect(() => {
    const prefetchAssets = async () => {
      // Prefetch images
      await Promise.all([
        prefetch(staticFile('image1.jpg')),
        prefetch(staticFile('image2.jpg')),
        prefetch(staticFile('video.mp4')),
      ]);

      setAssetsReady(true);
      continueRender(handle);
    };

    prefetchAssets();
  }, [handle]);

  if (!assetsReady) return null;

  return <MainComposition />;
};
```

### Memoization for Expensive Calculations

```tsx
import { useMemo, useCallback } from 'react';

const OptimizedComponent: React.FC<{ data: number[] }> = ({ data }) => {
  const frame = useCurrentFrame();

  // Memoize expensive calculation
  const processedData = useMemo(() => {
    return data.map((item) => {
      // Expensive transformation
      return Math.sqrt(item) * Math.PI;
    });
  }, [data]); // Only recalculate when data changes

  // Memoize based on frame ranges, not every frame
  const animationPhase = useMemo(() => {
    const phase = Math.floor(frame / 30);
    return phase;
  }, [Math.floor(frame / 30)]); // Only update every 30 frames

  // For frame-dependent values, calculate only what's needed
  const currentValue = useMemo(() => {
    // Find relevant data point for current frame
    const index = Math.min(
      Math.floor(frame / 10),
      processedData.length - 1
    );
    return processedData[index];
  }, [frame, processedData]);

  return <div>{currentValue}</div>;
};
```

### React.memo for Child Components

```tsx
// Prevent unnecessary re-renders of static components
const StaticBackground = React.memo<{ color: string }>(({ color }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: color }} />
  );
});

// With custom comparison
const AnimatedElement = React.memo<{
  x: number;
  y: number;
  children: React.ReactNode;
}>(
  ({ x, y, children }) => {
    return (
      <div style={{ transform: `translate(${x}px, ${y}px)` }}>
        {children}
      </div>
    );
  },
  (prevProps, nextProps) => {
    // Only re-render if position changes significantly
    return (
      Math.abs(prevProps.x - nextProps.x) < 1 &&
      Math.abs(prevProps.y - nextProps.y) < 1
    );
  }
);
```

## Render Performance

### Optimize Component Structure

```tsx
// Bad: Everything re-renders every frame
const BadComposition: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill>
      <StaticHeader />  {/* Re-renders every frame! */}
      <AnimatedContent frame={frame} />
      <StaticFooter />  {/* Re-renders every frame! */}
    </AbsoluteFill>
  );
};

// Good: Isolate animated components
const GoodComposition: React.FC = () => {
  return (
    <AbsoluteFill>
      <StaticHeader />  {/* Doesn't re-render */}
      <AnimatedSection />  {/* Only this re-renders */}
      <StaticFooter />  {/* Doesn't re-render */}
    </AbsoluteFill>
  );
};

// AnimatedSection contains useCurrentFrame internally
const AnimatedSection: React.FC = () => {
  const frame = useCurrentFrame();
  return <AnimatedContent frame={frame} />;
};
```

### Avoid Expensive Operations in Render

```tsx
// Bad: Heavy operation every frame
const BadComponent: React.FC<{ items: string[] }> = ({ items }) => {
  const frame = useCurrentFrame();

  // This sorts on every frame!
  const sortedItems = items.sort();

  return <div>{sortedItems.map(item => ...)}</div>;
};

// Good: Pre-compute or memoize
const GoodComponent: React.FC<{ items: string[] }> = ({ items }) => {
  const frame = useCurrentFrame();

  // Only sorts when items change
  const sortedItems = useMemo(() => [...items].sort(), [items]);

  return <div>{sortedItems.map(item => ...)}</div>;
};
```

### Virtualization for Many Elements

```tsx
// For compositions with many elements, only render visible ones
const VirtualizedList: React.FC<{
  items: string[];
  itemHeight: number;
  viewportHeight: number;
}> = ({ items, itemHeight, viewportHeight }) => {
  const frame = useCurrentFrame();

  // Calculate scroll position based on frame
  const scrollTop = frame * 5; // 5px per frame scroll

  // Determine visible range
  const startIndex = Math.floor(scrollTop / itemHeight);
  const endIndex = Math.min(
    startIndex + Math.ceil(viewportHeight / itemHeight) + 1,
    items.length
  );

  // Only render visible items
  const visibleItems = items.slice(startIndex, endIndex);

  return (
    <div style={{ height: viewportHeight, overflow: 'hidden' }}>
      <div style={{ transform: `translateY(${-scrollTop % itemHeight}px)` }}>
        {visibleItems.map((item, index) => (
          <div key={startIndex + index} style={{ height: itemHeight }}>
            {item}
          </div>
        ))}
      </div>
    </div>
  );
};
```

## CSS Performance

### Use GPU-Accelerated Properties

```tsx
// Good: GPU-accelerated properties
const GpuAccelerated: React.FC = () => {
  const frame = useCurrentFrame();
  const x = frame * 2;
  const scale = 1 + frame * 0.01;
  const opacity = Math.min(1, frame / 30);

  return (
    <div
      style={{
        transform: `translateX(${x}px) scale(${scale})`,
        opacity,
        willChange: 'transform, opacity', // Hint to browser
      }}
    >
      Content
    </div>
  );
};

// Bad: Layout-triggering properties
const LayoutThrashing: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <div
      style={{
        // These trigger layout recalculation
        width: `${frame}px`,
        height: `${frame}px`,
        left: `${frame}px`,
        top: `${frame}px`,
        margin: `${frame}px`,
      }}
    >
      Content
    </div>
  );
};
```

### Reduce Paint Complexity

```tsx
// Simplify complex shadows/gradients when possible
const SimplifiedShadow: React.FC = () => {
  const frame = useCurrentFrame();

  // Bad: Complex shadow every frame
  const complexShadow = `
    0 0 ${frame}px rgba(0,0,0,0.1),
    0 0 ${frame * 2}px rgba(0,0,0,0.1),
    0 0 ${frame * 3}px rgba(0,0,0,0.1)
  `;

  // Good: Simpler shadow with opacity animation
  const simpleShadow = '0 0 20px rgba(0,0,0,0.3)';
  const shadowOpacity = Math.min(1, frame / 30);

  return (
    <div style={{ boxShadow: simpleShadow, opacity: shadowOpacity }}>
      Content
    </div>
  );
};
```

## Memory Management

### Cleanup Resources

```tsx
const ResourceManagedComponent: React.FC = () => {
  const [resource, setResource] = useState<any>(null);

  useEffect(() => {
    // Create resource
    const res = createExpensiveResource();
    setResource(res);

    // Cleanup on unmount
    return () => {
      res.dispose();
    };
  }, []);

  return resource ? <RenderResource resource={resource} /> : null;
};
```

### Handle Large Data Sets

```tsx
// Stream data instead of loading all at once
const LargeDataComponent: React.FC<{ dataUrl: string }> = ({ dataUrl }) => {
  const frame = useCurrentFrame();
  const [currentChunk, setCurrentChunk] = useState<any[]>([]);
  const [handle] = useState(() => delayRender('Loading data chunk'));

  useEffect(() => {
    const chunkIndex = Math.floor(frame / 100);

    // Load only the chunk needed for current frames
    fetch(`${dataUrl}?chunk=${chunkIndex}`)
      .then((res) => res.json())
      .then((data) => {
        setCurrentChunk(data);
        continueRender(handle);
      });

    return () => {
      // Cancel pending requests
    };
  }, [Math.floor(frame / 100), dataUrl, handle]);

  return <DataVisualization data={currentChunk} />;
};
```

## Benchmark Tools

### Frame Timing Analysis

```tsx
// Add to root composition for performance monitoring
const PerformanceBenchmark: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const frame = useCurrentFrame();
  const frameTimings = useRef<number[]>([]);
  const lastFrame = useRef<number>(performance.now());

  useEffect(() => {
    const now = performance.now();
    const frameTime = now - lastFrame.current;
    lastFrame.current = now;

    frameTimings.current.push(frameTime);

    // Log every 30 frames
    if (frame % 30 === 0 && frame > 0) {
      const recent = frameTimings.current.slice(-30);
      const avg = recent.reduce((a, b) => a + b, 0) / recent.length;
      const max = Math.max(...recent);
      const min = Math.min(...recent);

      console.log(`Performance (frames ${frame - 29}-${frame}):`);
      console.log(`  Avg: ${avg.toFixed(1)}ms`);
      console.log(`  Min: ${min.toFixed(1)}ms`);
      console.log(`  Max: ${max.toFixed(1)}ms`);
    }
  }, [frame]);

  return <>{children}</>;
};
```

### Memory Usage Tracking

```tsx
const MemoryMonitor: React.FC = () => {
  const frame = useCurrentFrame();

  useEffect(() => {
    if (frame % 60 === 0 && 'memory' in performance) {
      const memory = (performance as any).memory;
      console.log(`Memory at frame ${frame}:`);
      console.log(`  Used: ${(memory.usedJSHeapSize / 1024 / 1024).toFixed(1)}MB`);
      console.log(`  Total: ${(memory.totalJSHeapSize / 1024 / 1024).toFixed(1)}MB`);
    }
  }, [frame]);

  return null;
};
```

## Performance Checklist

### Pre-Render Checklist

```markdown
## Performance Checklist

### Assets
- [ ] Images optimized and sized appropriately
- [ ] Videos converted to efficient codecs
- [ ] Fonts subset to required characters
- [ ] Unnecessary assets removed

### Code
- [ ] Heavy calculations use useMemo
- [ ] Static components wrapped in React.memo
- [ ] useCurrentFrame isolated to necessary components
- [ ] No operations inside render that could be pre-computed
- [ ] Web Workers used for heavy processing

### Rendering
- [ ] OffthreadVideo used for video playback
- [ ] delayRender/continueRender for async operations
- [ ] Appropriate concurrency setting for hardware
- [ ] Test render completed successfully

### CSS
- [ ] Animations use transform/opacity (GPU accelerated)
- [ ] No layout-triggering properties animated
- [ ] Complex filters/shadows simplified where possible
```

## Summary

Key performance optimizations:
1. Use OffthreadVideo for video playback
2. Offload heavy calculations to Web Workers
3. Memoize expensive computations with useMemo
4. Isolate frame-dependent code to minimize re-renders
5. Optimize assets before using in compositions
6. Use GPU-accelerated CSS properties
7. Implement proper cleanup for resources
8. Profile and benchmark to identify bottlenecks
9. Prefetch assets before they're needed
10. Use appropriate concurrency settings for rendering
