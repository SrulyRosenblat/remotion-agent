/**
 * Remotion Root - Composition Registration
 *
 * All video compositions are registered here.
 */

import React from 'react';
import { Composition, Still } from 'remotion';

// Import compositions
import { IntroAnimation, introAnimationSchema } from './compositions/IntroAnimation';
import { TextReveal, textRevealSchema } from './compositions/TextReveal';
import { Slideshow, slideshowSchema } from './compositions/Slideshow';
import { LogoAnimation, logoAnimationSchema } from './compositions/LogoAnimation';
import { ParticleBackground, particleBackgroundSchema } from './compositions/ParticleBackground';
import { Thumbnail, thumbnailSchema } from './compositions/Thumbnail';

// Constants
const FPS = 30;
const DURATION_SECONDS = {
  intro: 10,
  textReveal: 5,
  slideshow: 30,
  logo: 5,
  particles: 15,
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Intro Animation - Professional video intro */}
      <Composition
        id="IntroAnimation"
        component={IntroAnimation}
        durationInFrames={DURATION_SECONDS.intro * FPS}
        fps={FPS}
        width={1920}
        height={1080}
        schema={introAnimationSchema}
        defaultProps={{
          title: 'Welcome',
          subtitle: 'Your Story Begins',
          backgroundColor: '#0f0f23',
          primaryColor: '#6366f1',
          accentColor: '#ec4899',
        }}
      />

      {/* Text Reveal - Animated text reveal effect */}
      <Composition
        id="TextReveal"
        component={TextReveal}
        durationInFrames={DURATION_SECONDS.textReveal * FPS}
        fps={FPS}
        width={1920}
        height={1080}
        schema={textRevealSchema}
        defaultProps={{
          text: 'Create Amazing Videos',
          fontFamily: 'Arial',
          fontSize: 80,
          textColor: '#ffffff',
          backgroundColor: '#1a1a2e',
          animationType: 'fade',
        }}
      />

      {/* Slideshow - Image slideshow with transitions */}
      <Composition
        id="Slideshow"
        component={Slideshow}
        durationInFrames={DURATION_SECONDS.slideshow * FPS}
        fps={FPS}
        width={1920}
        height={1080}
        schema={slideshowSchema}
        defaultProps={{
          images: [
            'https://picsum.photos/1920/1080?random=1',
            'https://picsum.photos/1920/1080?random=2',
            'https://picsum.photos/1920/1080?random=3',
          ],
          transitionDuration: 30,
          transitionType: 'fade',
          showCaptions: false,
          captions: [],
        }}
      />

      {/* Logo Animation - Animated logo reveal */}
      <Composition
        id="LogoAnimation"
        component={LogoAnimation}
        durationInFrames={DURATION_SECONDS.logo * FPS}
        fps={FPS}
        width={1920}
        height={1080}
        schema={logoAnimationSchema}
        defaultProps={{
          logoText: 'BRAND',
          tagline: 'Innovation Redefined',
          backgroundColor: '#000000',
          logoColor: '#ffffff',
          accentColor: '#3b82f6',
          animationStyle: 'scale',
        }}
      />

      {/* Particle Background - Animated particles */}
      <Composition
        id="ParticleBackground"
        component={ParticleBackground}
        durationInFrames={DURATION_SECONDS.particles * FPS}
        fps={FPS}
        width={1920}
        height={1080}
        schema={particleBackgroundSchema}
        defaultProps={{
          particleCount: 100,
          particleColor: '#6366f1',
          backgroundColor: '#0f0f23',
          speed: 1,
          size: 4,
          connectParticles: true,
        }}
      />

      {/* Thumbnail - Static thumbnail generator */}
      <Still
        id="Thumbnail"
        component={Thumbnail}
        width={1920}
        height={1080}
        schema={thumbnailSchema}
        defaultProps={{
          title: 'Video Title',
          subtitle: 'Subtitle Text',
          backgroundColor: '#1a1a2e',
          textColor: '#ffffff',
          accentColor: '#6366f1',
        }}
      />

      {/* Instagram Story variant */}
      <Composition
        id="IntroAnimation-Story"
        component={IntroAnimation}
        durationInFrames={DURATION_SECONDS.intro * FPS}
        fps={FPS}
        width={1080}
        height={1920}
        schema={introAnimationSchema}
        defaultProps={{
          title: 'Welcome',
          subtitle: 'Your Story Begins',
          backgroundColor: '#0f0f23',
          primaryColor: '#6366f1',
          accentColor: '#ec4899',
        }}
      />

      {/* Square variant for social media */}
      <Composition
        id="IntroAnimation-Square"
        component={IntroAnimation}
        durationInFrames={DURATION_SECONDS.intro * FPS}
        fps={FPS}
        width={1080}
        height={1080}
        schema={introAnimationSchema}
        defaultProps={{
          title: 'Welcome',
          subtitle: 'Your Story Begins',
          backgroundColor: '#0f0f23',
          primaryColor: '#6366f1',
          accentColor: '#ec4899',
        }}
      />
    </>
  );
};
