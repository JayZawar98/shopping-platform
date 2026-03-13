import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Send, Sparkles, MessageCircle, HelpCircle } from 'lucide-react';
import axios from 'axios';

const ChatAssistant = ({ isOpen, onClose, context }) => {
    const [messages, setMessages] = useState([
        { role: 'assistant', text: 'Welcome to your personal Style Atelier. I can help you find pieces, refine your look, or explain the aesthetic details of your current search. How may I assist you today?' }
    ]);
    const [input, setInput] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const scrollRef = useRef(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages, isTyping]);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMsg = { role: 'user', text: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsTyping(true);

        try {
            console.log("Sending Chat Request with context:", context?.attributes);
            const response = await axios.post('/api/v2/chat', {
                message: input,
                image_embedding: context?.embedding || null,
                image_attributes: context?.attributes || null
            });

            setMessages(prev => [...prev, {
                role: 'assistant',
                text: response.data.response,
                products: response.data.products || []
            }]);
        } catch (error) {
            console.error("Chat failed:", error);
            setMessages(prev => [...prev, {
                role: 'assistant',
                text: 'I apologize, but I am having trouble connecting to the boutique library right now. Please try again in a moment.'
            }]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
        <AnimatePresence>
            {isOpen && (
                <motion.div
                    initial={{ opacity: 0, x: 100, scale: 0.95 }}
                    animate={{ opacity: 1, x: 0, scale: 1 }}
                    exit={{ opacity: 0, x: 100, scale: 0.95 }}
                    className="fixed top-6 right-6 bottom-6 w-full md:w-[420px] z-[100] liquid-glass flex flex-col shadow-2xl rounded-[32px] overflow-hidden"
                >
                    {/* Ambient Glow behind the glass - Vivid Mesh Effect */}
                    <div className="absolute -z-10 inset-0 pointer-events-none">
                        <div className="absolute top-[-20%] right-[-10%] w-[300px] h-[300px] bg-gold/20 blur-[100px] rounded-full" />
                        <div className="absolute bottom-[-10%] left-[-10%] w-[250px] h-[250px] bg-ink/10 blur-[80px] rounded-full" />
                    </div>

                    {/* Atelier Header */}
                    <div className="p-8 border-b border-white/30 flex justify-between items-center bg-white/5 backdrop-blur-md">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 bg-white/20 rounded-full flex items-center justify-center text-ink shadow-lg border border-white/40">
                                <Sparkles size={20} />
                            </div>
                            <div>
                                <h4 className="text-2xl font-display text-ink">AI Stylist</h4>
                                <div className="flex items-center gap-2">
                                    <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse shadow-[0_0_8px_rgba(34,197,94,0.6)]" />
                                    <span className="text-[10px] font-accent tracking-widest text-gray-400 uppercase">Atmospheric AI</span>
                                </div>
                            </div>
                        </div>
                        <button onClick={onClose} className="w-10 h-10 rounded-full hover:bg-white/20 flex items-center justify-center transition-colors">
                            <X size={20} />
                        </button>
                    </div>

                    {/* Chat Area */}
                    <div
                        ref={scrollRef}
                        className="flex-1 overflow-y-auto p-8 space-y-6 scrollbar-hide"
                    >
                        {messages.map((msg, i) => (
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                key={i}
                                className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}
                            >
                                <div className={`max-w-[85%] p-5 rounded-3xl shadow-lg border backdrop-blur-xl ${msg.role === 'user'
                                    ? 'bg-ink/90 text-white border-white/10'
                                    : 'bg-white/15 text-ink border-white/50 shadow-white/5'
                                    }`}>
                                    <p className={`text-[13px] ${msg.role === 'assistant' ? 'font-light leading-relaxed' : 'font-normal'}`}>
                                        {msg.text}
                                    </p>
                                </div>

                                {/* Carousel for Product Recommendations */}
                                {msg.role === 'assistant' && msg.products && msg.products.length > 0 && (
                                    <div className="mt-4 w-full overflow-x-auto pb-4 scrollbar-hide flex gap-3 pl-1">
                                        {msg.products.map((product) => (
                                            <motion.div
                                                initial={{ opacity: 0, scale: 0.9 }}
                                                animate={{ opacity: 1, scale: 1 }}
                                                key={product.id}
                                                className="min-w-[140px] w-[140px] bg-white border border-sand rounded-xl overflow-hidden shadow-sm hover:shadow-md transition-all cursor-pointer flex-shrink-0"
                                            >
                                                <div className="h-[180px] w-full overflow-hidden bg-gray-100">
                                                    <img
                                                        src={`/static/images/${product.image}`}
                                                        alt={product.name}
                                                        className="w-full h-full object-cover hover:scale-105 transition-transform duration-500"
                                                    />
                                                </div>
                                                <div className="p-3">
                                                    <h5 className="font-display text-sm truncate text-ink">{product.name}</h5>
                                                    <p className="font-accent text-[10px] text-gray-500">{product.brand}</p>
                                                    <p className="font-accent text-xs text-ink mt-1">${product.price}</p>
                                                </div>
                                            </motion.div>
                                        ))}
                                    </div>
                                )}
                            </motion.div>
                        ))}
                        {/* Typing Animation */}
                        {isTyping && (
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                className="flex justify-start"
                            >
                                <div className="bg-white/15 border border-white/50 shadow-sm backdrop-blur-xl p-4 rounded-3xl rounded-tl-none flex gap-1 items-center h-[42px]">
                                    <motion.div
                                        animate={{ y: [0, -4, 0] }}
                                        transition={{ duration: 0.6, repeat: Infinity, ease: "easeInOut" }}
                                        className="w-1.5 h-1.5 bg-ink/40 rounded-full"
                                    />
                                    <motion.div
                                        animate={{ y: [0, -4, 0] }}
                                        transition={{ duration: 0.6, repeat: Infinity, ease: "easeInOut", delay: 0.2 }}
                                        className="w-1.5 h-1.5 bg-ink/40 rounded-full"
                                    />
                                    <motion.div
                                        animate={{ y: [0, -4, 0] }}
                                        transition={{ duration: 0.6, repeat: Infinity, ease: "easeInOut", delay: 0.4 }}
                                        className="w-1.5 h-1.5 bg-ink/40 rounded-full"
                                    />
                                </div>
                            </motion.div>
                        )}
                    </div>

                    {/* Message Box */}
                    <div className="p-8 bg-white/5 backdrop-blur-2xl border-t border-white/20">
                        <div className="relative group">
                            <input
                                type="text"
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                                placeholder="Whisper style preferences..."
                                className="w-full bg-white/10 border border-white/30 rounded-full py-4 pl-6 pr-14 text-sm focus:outline-none focus:border-white/50 focus:bg-white/20 transition-all placeholder:text-gray-400 text-ink"
                            />
                            <button
                                onClick={handleSend}
                                className="absolute right-2 top-2 w-10 h-10 bg-white/30 text-ink rounded-full flex items-center justify-center hover:bg-gold hover:text-white transition-all active:scale-95 shadow-xl border border-white/20"
                            >
                                <Send size={16} />
                            </button>
                        </div>
                    </div>
                </motion.div>
            )}
        </AnimatePresence>
    );
};

export default ChatAssistant;
