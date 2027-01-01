export type Priority = 'low' | 'medium' | 'high';

export interface TodoItem {
  id: number;
  title: string;
  priority: Priority;
  done: boolean;
}
