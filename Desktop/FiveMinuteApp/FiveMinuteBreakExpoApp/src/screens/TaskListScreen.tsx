import React, { useEffect, useRef, useState } from 'react';
import { View, Text, FlatList, TouchableOpacity, StyleSheet } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { RouteProp } from '@react-navigation/native';
import { StackNavigationProp } from '@react-navigation/stack';
import seed from '../../__assets__/seed_tasks.json';
import { startGlobalTimer } from '../components/TimerBar';
import { getActiveTask, subscribeToActiveTask } from '../services/activeTaskState';

type RootStackParamList = {
  CategoryScreen: undefined;
  TaskList: { categoryId: string; highlightedTaskId?: string };
  Timer: { task: any };
};

type TaskListScreenRouteProp = RouteProp<RootStackParamList, 'TaskList'>;
type TaskListScreenNavigationProp = StackNavigationProp<RootStackParamList, 'TaskList'>;

type Props = {
  route: TaskListScreenRouteProp;
  navigation: TaskListScreenNavigationProp;
};

type Task = { id: string; category_id: string; text: string };

export default function TaskListScreen({ route, navigation }: Props) {
  const { categoryId, highlightedTaskId } = route.params;
  const flatListRef = useRef<FlatList>(null);
  const [activeTaskId, setActiveTaskId] = useState<string | null>(getActiveTask());
  
  // Filter tasks by category
  const tasks: Task[] = seed.tasks.filter(task => task.category_id === categoryId);
  // Find category name
  const category = seed.categories.find(cat => cat.id === categoryId);

  // Subscribe to active task changes
  useEffect(() => {
    const unsubscribe = subscribeToActiveTask(() => {
      setActiveTaskId(getActiveTask());
    });
    return unsubscribe;
  }, []);

  // Auto-scroll to highlighted task when component mounts
  useEffect(() => {
    if (highlightedTaskId && flatListRef.current) {
      const highlightedIndex = tasks.findIndex(task => task.id === highlightedTaskId);
      if (highlightedIndex !== -1) {
        // Position the highlighted task in the second position unless it's the first task
        const scrollToIndex = highlightedIndex === 0 ? 0 : Math.max(0, highlightedIndex - 1);
        
        // Use a small delay to ensure the FlatList is fully rendered
        setTimeout(() => {
          flatListRef.current?.scrollToIndex({
            index: scrollToIndex,
            animated: true,
            viewPosition: 0, // Position at the top of the visible area
          });
        }, 100);
      }
    }
  }, [highlightedTaskId, tasks]);

  const renderItem = ({ item }: { item: Task }) => {
    const isHighlighted = highlightedTaskId === item.id;
    const isActive = activeTaskId === item.id;
    const shouldHighlight = isHighlighted || isActive;
    
    return (
      <TouchableOpacity
        style={[
          styles.taskCard,
          shouldHighlight && styles.highlightedTaskCard
        ]}
        onPress={() => {
          startGlobalTimer(item.text, item.id);
        }}
      >
        <Text style={[
          styles.taskText,
          shouldHighlight && styles.highlightedTaskText
        ]}>
          {item.text}
        </Text>
        <Text style={[
          styles.startText,
          shouldHighlight && styles.highlightedStartText
        ]}>
          {isActive 
            ? "Timer running - Task in progress!" 
            : isHighlighted 
              ? "Currently selected - Timer started!" 
              : "Tap to start 60-second timer"
          }
        </Text>
      </TouchableOpacity>
    );
  };

  return (
    <LinearGradient
      colors={["#A1C2BD", "#E7F2EF"]}
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      style={styles.container}
    >
      <Text style={styles.title}>{category?.name} Tasks</Text>
      <FlatList
        ref={flatListRef}
        data={tasks}
        keyExtractor={(item) => item.id}
        renderItem={renderItem}
        style={styles.list}
        contentContainerStyle={styles.listContent}
        showsVerticalScrollIndicator={false}
        onScrollToIndexFailed={(info) => {
          // Fallback: scroll to offset if scrollToIndex fails
          const wait = new Promise(resolve => setTimeout(resolve, 500));
          wait.then(() => {
            flatListRef.current?.scrollToOffset({ offset: info.averageItemLength * info.index, animated: true });
          });
        }}
      />
      {/* Fade-out gradient overlay starting mid-screen */}
      <LinearGradient
        colors={[
          'transparent', 
          'rgba(161, 194, 189, 1)'
        ]}
        style={styles.fadeOverlay}
        pointerEvents="none"
      />
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 20,
    textAlign: 'center',
  },
  list: {
    flex: 1,
  },
  listContent: {
    paddingBottom: 400, // Extra space to scroll above timer (timer is ~320px + padding)
  },
  taskCard: {
    backgroundColor: '#f0f0f0',
    padding: 20,
    marginVertical: 8,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#ddd',
  },
  highlightedTaskCard: {
    backgroundColor: '#FFE4B5',
    borderColor: '#FF8C00',
    borderWidth: 2,
    shadowColor: '#FF8C00',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 6,
  },
  taskText: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 8,
  },
  highlightedTaskText: {
    fontWeight: 'bold',
    color: '#D2691E',
  },
  startText: {
    fontSize: 12,
    color: '#666',
    textAlign: 'center',
    fontStyle: 'italic',
  },
  highlightedStartText: {
    color: '#D2691E',
    fontWeight: 'bold',
    fontStyle: 'normal',
  },
  fadeOverlay: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    height: '75%', // Cover bottom 75% of screen to ensure complete coverage
    zIndex: 1,
  },
});