import React from 'react';
import { View, Text, TouchableOpacity, ImageBackground, StyleSheet } from 'react-native';
import { useFonts, Pacifico_400Regular } from '@expo-google-fonts/pacifico';

type SplashScreenProps = {
  navigation: any;
};

let splashImage: any;
try {
  splashImage = require('../../assets/splash-bg.png');
} catch (e) {
  splashImage = null;
  console.warn('Splash image not found:', e);
}

const SplashScreen: React.FC<SplashScreenProps> = ({ navigation }) => {
  const [fontsLoaded] = useFonts({ Pacifico_400Regular });
  const handleOpen = () => {
    navigation.replace('CategoryScreen');
  };

  if (!fontsLoaded) {
    return null;
  }

  const content = (
      <View style={styles.overlay}>
        <View style={styles.cascadeContainer}>
          <Text style={styles.cascade60}>Five</Text>
          <Text style={styles.cascadeSecond}>Minute</Text>
          <Text style={styles.cascadeBreak}>Break</Text>
        </View>
        <TouchableOpacity style={styles.openButton} onPress={handleOpen}>
          <Text style={styles.openButtonText}>Open</Text>
        </TouchableOpacity>
      </View>
  );

  if (splashImage) {
    return (
      <ImageBackground
        source={splashImage}
        style={styles.imageBackground}
        resizeMode="cover"
      >
        {content}
      </ImageBackground>
    );
  } else {
    return (
      <View style={styles.container}>{content}</View>
    );
  }
};

export default SplashScreen;

const styles = StyleSheet.create({
  container: {
    flex: 1,
    width: '100%',
    height: '100%',
    alignItems: 'center',
    justifyContent: 'flex-start',
    paddingTop: 30,
  },
  imageBackground: {
    flex: 1,
    width: '100%',
    height: '100%',
    alignItems: 'center',
    justifyContent: 'flex-start',
    marginTop: -90,
    transform: [
      { scale: 1.2 },
      { translateY: 50 }
    ],
  },
  overlay: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'flex-start',
    backgroundColor: 'rgba(187, 220, 229, 0.15)',
    width: '100%',
    height: '100%',
  },
  cascadeContainer: {
    marginTop: 160,
    marginBottom: 40,
    alignItems: 'center',
    width: '100%',
    marginLeft: -40,
  },
  cascade60: {
    fontSize: 48,
  color: '#1DE9B6', // bright teal
    fontFamily: 'Pacifico_400Regular',
    marginBottom: 0,
    textShadowColor: '#000',
    textShadowOffset: { width: 2, height: 2 },
    textShadowRadius: 4,
    transform: [{ skewX: '10deg' }],
    marginLeft: -180,
  },
  cascadeSecond: {
    fontSize: 42,
    color: '#1DE9B6', // bright teal
    fontFamily: 'Pacifico_400Regular',
    marginTop: -48,
    paddingLeft: 32,
    textShadowColor: '#000',
    textShadowOffset: { width: 2, height: 2 },
    textShadowRadius: 4,
  },
  cascadeBreak: {
    fontSize: 42,
    color: '#1DE9B6', // bright teal
    fontFamily: 'Pacifico_400Regular',
    marginTop: -48,
  paddingLeft: 220,
    textShadowColor: '#000',
    textShadowOffset: { width: 2, height: 2 },
    textShadowRadius: 4,
  },
  openButton: {
    marginTop: 290,
    alignSelf: 'center',
    backgroundColor: '#19183B',
    paddingHorizontal: 54,
    paddingVertical: 24,
    borderRadius: 40,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
    elevation: 3,
  },
  openButtonText: {
    color: '#fff',
    fontSize: 42,
    fontWeight: 'bold',
    fontFamily: 'Nunito_700Bold',
  },
});

//
