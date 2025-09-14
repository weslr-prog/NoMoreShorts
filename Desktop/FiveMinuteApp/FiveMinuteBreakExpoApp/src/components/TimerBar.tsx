import React, { useState, useEffect, useRef } from 'react';
import { Animated } from 'react-native';
import { View, Text, StyleSheet, TouchableOpacity, Alert } from 'react-native';
import { Audio } from 'expo-av';
import * as Haptics from 'expo-haptics';
import TimerLogic from '../services/timerLogic';
import { setActiveTask } from '../services/activeTaskState';

type TimerBarProps = {
  onTimerComplete?: () => void;
};

export default function TimerBar({ onTimerComplete }: TimerBarProps) {
  const [timeLeft, setTimeLeft] = useState(60);
  const [isRunning, setIsRunning] = useState(false);
  const [currentTask, setCurrentTask] = useState<string | null>(null);
  const [timer, setTimer] = useState<TimerLogic | null>(null);
  const pulseAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    // Create timer instance when component mounts
    const timerInstance = new TimerLogic(
      5, // 5 seconds for testing
      (secondsLeft) => setTimeLeft(secondsLeft), // onTick
      async () => {
        // onComplete
        setIsRunning(false);
        setCurrentTask(null);
        setActiveTask(null); // Clear the active task when timer completes
        // Play sound BEFORE showing notification
        // Visual feedback workaround: flash timer bar color
        for (let i = 0; i < 3; i++) {
          setTimeout(() => {
            pulseAnim.setValue(1);
            setTimeout(() => pulseAnim.setValue(0), 150);
          }, i * 300);
        }
        onTimerComplete?.();
        Alert.alert(
          '🎉 Time\'s Up!', 
          'Great job on your 60-second break!', 
          [{ text: 'OK', style: 'default' }]
        );
        await playCompletionSound();
      }
    );
    setTimer(timerInstance);

    return () => {
      // Cleanup timer on unmount
      timerInstance.pause();
    };
  }, [onTimerComplete]);

  // Pulse animation effect
  useEffect(() => {
    let loopAnim: Animated.CompositeAnimation | undefined;
    if (isRunning) {
      loopAnim = Animated.loop(
        Animated.sequence([
          Animated.timing(pulseAnim, {
            toValue: 1,
            duration: 1200,
            useNativeDriver: false,
          }),
          Animated.timing(pulseAnim, {
            toValue: 0,
            duration: 1200,
            useNativeDriver: false,
          }),
        ])
      );
      loopAnim.start();
    } else {
      pulseAnim.stopAnimation();
      pulseAnim.setValue(0);
    }
    return () => {
      if (loopAnim) loopAnim.stop();
    };
  }, [isRunning, pulseAnim]);

  const startTimer = (taskText: string) => {
    if (timer) {
      timer.reset();
      timer.start();
      setIsRunning(true);
      setCurrentTask(taskText);
    }
  };

  const pauseTimer = () => {
    if (timer) {
      timer.pause();
      setIsRunning(false);
    }
  };

  const resetTimer = () => {
    if (timer) {
      timer.reset();
      setIsRunning(false);
      setCurrentTask(null);
    }
  };

  // Sound function - plays completion sound with expo-av (simple approach)
  const playCompletionSound = async () => {
    try {
      console.log('[Sound] Creating new sound instance for WAV');
      // Create and play sound in one step without storing reference
      await Audio.Sound.createAsync(
        require('../../assets/sounds/gong.wav'),
        { shouldPlay: true, volume: 1.0, isLooping: false }
      );
      console.log('🔔 WAV gong played successfully!');
    } catch (wavError) {
      console.log('[Sound] WAV error, trying MP3:', wavError);
      try {
        console.log('[Sound] Creating new sound instance for MP3');
        await Audio.Sound.createAsync(
          require('../../assets/sounds/gong.mp3'),
          { shouldPlay: true, volume: 1.0, isLooping: false }
        );
        console.log('🔔 MP3 gong played successfully!');
      } catch (mp3Error) {
        console.log('[Sound] MP3 error:', mp3Error);
      }
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  // Expose start function globally
  useEffect(() => {
    setGlobalTimerRef({ startTimer });
    return () => setGlobalTimerRef(null);
  }, [timer]);

  // Interpolate background color for pulse
  const pulseColor = pulseAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ['#D97A3A', '#C9A86A'], // Burnt Orange to Ochre
  });

  // Animate the time text color/opacity for pulse effect
  // Always use dark text for visibility
  const pulseTextColor = '#19183B';
  const pulseTextOpacity = 1;

  return (
    <View style={styles.container}>
      <Animated.View style={
        isRunning
          ? [
              styles.timerButton,
              { backgroundColor: pulseColor },
              { borderColor: styles.timerButtonActive.borderColor },
              { shadowColor: styles.timerButtonActive.shadowColor },
              { shadowOpacity: styles.timerButtonActive.shadowOpacity }
            ]
          : [styles.timerButton]
      }>
        <Animated.Text
          style={
            isRunning
              ? [
                  styles.timeText,
                  { color: pulseTextColor, opacity: pulseTextOpacity }
                ]
              : [styles.timeText]
          }
        >
          {formatTime(timeLeft)}
        </Animated.Text>
      </Animated.View>
    </View>
  );
}

// Global timer instance to share across screens
let globalTimerRef: { startTimer: (task: string) => void } | null = null;

export const setGlobalTimerRef = (ref: { startTimer: (task: string) => void } | null) => {
  globalTimerRef = ref;
};

export const startGlobalTimer = (taskText: string, taskId?: string) => {
  if (globalTimerRef) {
    if (taskId) {
      setActiveTask(taskId);
    }
    globalTimerRef.startTimer(taskText);
  }
};

const styles = StyleSheet.create({
  container: {
    position: 'absolute',
    bottom: 32,
    left: 0,
    right: 0,
    alignItems: 'center',
    paddingHorizontal: 20,
    zIndex: 10,
  },
  timerButton: {
    backgroundColor: '#34495e',
    borderRadius: 160,
    width: 320,
    height: 320,
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 8,
    },
    shadowOpacity: 0.25,
    shadowRadius: 12,
    elevation: 8,
    borderWidth: 4,
    borderColor: '#2c3e50',
  },
  timerButtonActive: {
    backgroundColor: '#708238', // Olive Green
    borderColor: '#556B2F',
    shadowColor: '#708238',
    shadowOpacity: 0.4,
  },
  timeText: {
    color: '#ecf0f1',
    fontSize: 80,
    fontWeight: 'bold',
    fontFamily: 'monospace',
  },
  timeTextActive: {
    color: '#ffffff',
  },
  pauseButton: {
    marginTop: 24,
    backgroundColor: '#e67e22',
    paddingHorizontal: 32,
    paddingVertical: 16,
    borderRadius: 32,
    elevation: 2,
  },
  pauseButtonText: {
    color: '#fff',
    fontSize: 24,
    fontWeight: 'bold',
  },
  startButton: {
    marginTop: 24,
    backgroundColor: '#708238',
    paddingHorizontal: 32,
    paddingVertical: 16,
    borderRadius: 32,
    elevation: 2,
  },
  startButtonText: {
    color: '#fff',
    fontSize: 24,
    fontWeight: 'bold',
  },
  taskText: {
    marginTop: 16,
    color: '#708238',
    fontSize: 20,
    fontWeight: '600',
  },
});