import { StatusBar } from 'expo-status-bar';
import { View, StyleSheet } from 'react-native';
import { useState, useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { Audio } from 'expo-av';
import CategoryScreen from './src/screens/CategoryScreen';
import TaskListScreen from './src/screens/TaskListScreen';
import SplashScreen from './src/screens/SplashScreen';
import TimerBar from './src/components/TimerBar';


export type RootStackParamList = {
  SplashScreen: undefined;
  CategoryScreen: undefined;
  TaskList: { categoryId: string };
};

const Stack = createStackNavigator<RootStackParamList>();

export default function App() {
  const [currentRoute, setCurrentRoute] = useState('SplashScreen');
  
  // Configure audio once on app start
  useEffect(() => {
    Audio.setAudioModeAsync({
      playsInSilentModeIOS: true,
      allowsRecordingIOS: false,
      staysActiveInBackground: false,
    }).then(() => {
      console.log('Audio mode configured');
    }).catch(error => {
      console.log('Audio configuration error:', error);
    });
  }, []);
  
  return (
    <View style={styles.container}>
      <NavigationContainer
        onStateChange={state => {
          const route = state?.routes[state.index]?.name ?? 'SplashScreen';
          setCurrentRoute(route);
        }}
      >
        <Stack.Navigator initialRouteName="SplashScreen" screenOptions={{ headerShown: false }}>
          <Stack.Screen 
            name="SplashScreen" 
            component={SplashScreen} 
          />
          <Stack.Screen 
            name="CategoryScreen" 
            component={CategoryScreen} 
            options={{ title: '5-Minute Break', headerShown: true }}
          />
          <Stack.Screen 
            name="TaskList" 
            component={TaskListScreen} 
            options={{ title: 'Choose a Task', headerShown: true }}
          />
        </Stack.Navigator>
      </NavigationContainer>
      {currentRoute !== 'SplashScreen' && <TimerBar />}
      <StatusBar style="auto" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
});
