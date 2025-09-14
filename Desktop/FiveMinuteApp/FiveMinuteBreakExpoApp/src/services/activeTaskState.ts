// Global state management for tracking the currently active task
let activeTaskId: string | null = null;
let listeners: (() => void)[] = [];

export const setActiveTask = (taskId: string | null) => {
  activeTaskId = taskId;
  notifyListeners();
};

export const getActiveTask = (): string | null => {
  return activeTaskId;
};

export const subscribeToActiveTask = (listener: () => void) => {
  listeners.push(listener);
  return () => {
    listeners = listeners.filter(l => l !== listener);
  };
};

const notifyListeners = () => {
  listeners.forEach(listener => listener());
};