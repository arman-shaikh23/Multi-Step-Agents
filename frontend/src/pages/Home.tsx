import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FlaskConical, Brain, BookOpen, BarChart3, ArrowRight, Zap, Shield, Layers } from 'lucide-react';

const features = [
  {
    icon: Layers,
    title: 'Three Framework Comparison',
    description: 'Run the same query through LangChain, LlamaIndex, and a Pure SDK agent side-by-side.',
  },
  {
    icon: Brain,
    title: 'Dual Memory System',
    description: 'Short-term conversation memory and long-term SQLite-backed persistent memory.',
  },
  {
    icon: BookOpen,
    title: 'RAG with PDF Upload',
    description: 'Upload documents, chunk with embeddings, store in ChromaDB, and cite sources.',
  },
  {
    icon: BarChart3,
    title: 'Performance Metrics',
    description: 'Compare latency, token usage, tool calls, and cost estimates across frameworks.',
  },
  {
    icon: Zap,
    title: 'NVIDIA NIM Powered',
    description: 'Uses meta/llama-3.1-8b-instruct via NVIDIA NIM for all LLM interactions.',
  },
  {
    icon: Shield,
    title: 'Production Ready',
    description: 'Rate limiting, input validation, structured logging, and comprehensive tests.',
  },
];

const frameworks = [
  { name: 'LangChain', desc: 'Tool-calling agent with AgentExecutor', color: 'border-green-500/50 bg-green-500/10' },
  { name: 'LlamaIndex', desc: 'FunctionAgent workflow with query engine', color: 'border-purple-500/50 bg-purple-500/10' },
  { name: 'Pure SDK', desc: 'Manual planner → tool → observation loop', color: 'border-orange-500/50 bg-orange-500/10' },
];

export default function Home() {
  return (
    <div className="max-w-6xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center mb-16"
      >
        <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-brand-600 to-purple-600 bg-clip-text text-transparent">
          Agent Framework Lab
        </h1>
        <p className="text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto mb-8">
          Compare AI agent implementations across frameworks. Learn how agents work internally
          with tools, memory, retrieval, and reasoning loops.
        </p>
        <Link to="/playground" className="btn-primary text-lg px-8 py-3">
          <FlaskConical className="w-5 h-5" />
          Open Playground
          <ArrowRight className="w-5 h-5" />
        </Link>
      </motion.div>

      <div className="grid md:grid-cols-3 gap-4 mb-16">
        {frameworks.map((fw, i) => (
          <motion.div
            key={fw.name}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className={`glass-card border-2 ${fw.color}`}
          >
            <h3 className="font-bold text-lg mb-2">{fw.name}</h3>
            <p className="text-sm text-gray-500 dark:text-gray-400">{fw.desc}</p>
          </motion.div>
        ))}
      </div>

      <h2 className="text-2xl font-bold mb-8 text-center">Platform Features</h2>
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {features.map((feature, i) => (
          <motion.div
            key={feature.title}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3 + i * 0.05 }}
            className="glass-card hover:shadow-2xl transition-shadow duration-300"
          >
            <feature.icon className="w-8 h-8 text-brand-500 mb-4" />
            <h3 className="font-semibold mb-2">{feature.title}</h3>
            <p className="text-sm text-gray-500 dark:text-gray-400">{feature.description}</p>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
