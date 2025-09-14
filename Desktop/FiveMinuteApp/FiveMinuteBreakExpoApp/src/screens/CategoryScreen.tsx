import React from 'react';
import { useFonts, Nunito_700Bold } from '@expo-google-fonts/nunito';
import { View, Text, FlatList, TouchableOpacity, StyleSheet, Dimensions } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { StackNavigationProp } from '@react-navigation/stack';
import { MaterialIcons } from '@expo/vector-icons';
import seed from '../../__assets__/seed_tasks.json';
import { startGlobalTimer } from '../components/TimerBar';

type RootStackParamList = {
  CategoryScreen: undefined;
  TaskList: { categoryId: string; highlightedTaskId?: string };
  Timer: { task: any };
};

type CategoryScreenNavigationProp = StackNavigationProp<RootStackParamList, 'CategoryScreen'>;

type Props = {
  navigation: CategoryScreenNavigationProp;
};

type Category = { id: string; name: string };

const categories: Category[] = seed.categories;

export default function CategoryScreen({ navigation }: Props) {
  const [fontsLoaded] = useFonts({ Nunito_700Bold });
  const getRandomTask = () => {
    // First, choose a random category
    const randomCategoryIndex = Math.floor(Math.random() * seed.categories.length);
    const randomCategory = seed.categories[randomCategoryIndex];
    // Then, get all tasks for that category
    const categoryTasks = seed.tasks.filter(task => task.category_id === randomCategory.id);
    // Finally, choose a random task from that category
    if (categoryTasks.length > 0) {
      const randomTaskIndex = Math.floor(Math.random() * categoryTasks.length);
      const randomTask = categoryTasks[randomTaskIndex];
      // Navigate to the task list with the selected task highlighted
      navigation.navigate('TaskList', {
        categoryId: randomCategory.id,
        highlightedTaskId: randomTask.id
      });
      // Start the timer with the selected task
      startGlobalTimer(randomTask.text, randomTask.id);
    }
  };
  if (!fontsLoaded) {
    return null;
  }
  return (
    <LinearGradient
      colors={["#7FB685", "#ECEEDF", "#D9C4B0", "#CFAB8D"]}
      start={{ x: 0, y: 0 }}
      end={{ x: 0, y: 1 }}
      style={styles.container}
    >
      {/* Random Task Button */}
      <TouchableOpacity
        style={styles.randomButton}
        onPress={getRandomTask}
        activeOpacity={0.8}
      >
        <LinearGradient
          colors={["#FFB347", "#FF8C00"]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={styles.randomButtonGradient}
        >
          <MaterialIcons name="refresh" size={60} color="#19183B" />
        </LinearGradient>
      </TouchableOpacity>
      <View style={styles.buttonStack}>
        {categories.map((item, idx) => {
          // Fun button 50%, Entertainment 70%, others 80%
          let buttonWidth: any = '80%';
          if (item.name === 'Entertainment') buttonWidth = '70%';
          if (item.name === 'Fun') buttonWidth = '50%';
          if (item.name === 'Mini Projects' || item.name === 'Wellness') buttonWidth = '70%';
          // Add extra margin to last button to avoid timer overlap
          const extraMargin = idx === categories.length - 1 ? { marginBottom: 64 } : {};
          return (
            <TouchableOpacity
              key={item.id}
              accessible
              accessibilityLabel={`category-${item.id}`}
              style={[styles.horizontalButton, idx % 2 === 0 ? styles.leftButton : styles.rightButton, { width: buttonWidth }, extraMargin]}
              activeOpacity={0.85}
              onPress={() => navigation.navigate('TaskList', { categoryId: item.id })}
            >
              <LinearGradient
                colors={["#BBDCE5", "#CFAB8D"]}
                start={{ x: 1, y: 0 }}
                end={{ x: 0, y: 1 }}
                style={styles.buttonGradient}
              >
                <Text style={styles.title}>{item.name}</Text>
              </LinearGradient>
            </TouchableOpacity>
          );
        })}
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
    justifyContent: 'center',
    backgroundColor: '#FF6F61',
  },
  buttonStack: {
    flex: 1,
    justifyContent: 'flex-start',
    gap: 8,
    paddingTop: 0,
  },
  horizontalButton: {
    width: '80%',
    minHeight: 64,
    maxHeight: 80,
    borderRadius: 24,
    shadowColor: '#708993',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.18,
    shadowRadius: 16,
    elevation: 6,
    overflow: 'hidden',
    marginVertical: 12,
  },
  leftButton: {
    alignSelf: 'flex-start',
  },
  rightButton: {
    alignSelf: 'flex-end',
  },
  buttonGradient: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 24,
    paddingHorizontal: 18,
    minHeight: 64,
    borderRadius: 24,
    width: '100%',
    backgroundColor: '#E7F2EF',
  },
  title: {
    color: '#19183B',
    fontSize: 22,
    fontFamily: 'Nunito_700Bold',
    letterSpacing: 0.5,
    textAlign: 'center',
    flexWrap: 'nowrap',
    width: '100%',
  },
  randomButton: {
    position: 'absolute',
    top: 380,
    left: 40,
    width: 110,
    height: 110,
    borderRadius: 55,
    shadowColor: '#708993',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.2,
    shadowRadius: 8,
    elevation: 4,
    zIndex: 10,
  },
  randomButtonGradient: {
    width: '100%',
    height: '100%',
    borderRadius: 55,
    alignItems: 'center',
    justifyContent: 'center',
  },
});

