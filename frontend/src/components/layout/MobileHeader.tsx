import { Moon, Sun, Cpu } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';

export default function MobileHeader() {
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="md:hidden fixed top-0 left-0 right-0 glass border-b border-white/10 z-50 px-4 py-3 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <Cpu className="w-5 h-5 text-brand-500" />
        <span className="font-bold">Agent Framework Lab</span>
      </div>
      <button
        onClick={toggleTheme}
        className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
        aria-label="Toggle theme"
      >
        {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
      </button>
    </header>
  );
}
