import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShoppingBag, Search, Menu, Camera, Sparkles, Heart, User } from 'lucide-react';
import UploadZone from './components/UploadZone';
import ResultsGrid from './components/ResultsGrid';
import TryOnModal from './components/TryOnModal';
import ChatAssistant from './components/ChatAssistant';
import SmartStatus from './components/SmartStatus';

const App = () => {
    // Orchestrated by Antigravity - Timeless Atelier Synthesis V2.0 (High Readability)
    const [results, setResults] = useState([]);
    const [isSearching, setIsSearching] = useState(false);
    const [showAssistant, setShowAssistant] = useState(false);
    const [searchContext, setSearchContext] = useState(null);

    // VTON State
    const [userImage, setUserImage] = useState(null);
    const [activeTryOnProduct, setActiveTryOnProduct] = useState(null);

    return (
        <div className="min-h-screen bg-[#FAF9F6] text-[#1A1A1A] flex flex-col font-main font-light">
            {/* Elegant Navigation - Synced Liquid Glass */}
            <header className="px-8 py-6 flex justify-between items-center sticky top-0 z-50 liquid-glass !rounded-none !border-x-0 !border-t-0 border-b border-white/30 shadow-sm">
                <div className="flex items-center gap-12">
                    <h2 className="text-3xl font-display font-medium tracking-tight">Atelier AI</h2>
                    <nav className="hidden md:flex gap-8 nav-label pt-1">
                        <a href="#" className="hover:text-ink transition-colors border-b border-transparent hover:border-gold pb-1">Collection</a>
                        <a href="#" className="hover:text-ink transition-colors border-b border-transparent hover:border-gold pb-1">Discover</a>
                        <a href="#" className="hover:text-ink transition-colors border-b border-transparent hover:border-gold pb-1">About</a>
                    </nav>
                </div>

                <div className="flex items-center gap-6 text-gold">
                    <Heart size={20} className="cursor-pointer hover:text-ink transition-colors" />
                    <ShoppingBag size={20} className="cursor-pointer hover:text-ink transition-colors" />
                    <User size={20} className="cursor-pointer hover:text-ink transition-colors" />
                    <Menu size={24} className="md:hidden cursor-pointer" />
                </div>
            </header>

            <main className="flex-1 max-w-7xl mx-auto w-full px-8 pb-32">
                {/* Hero Section - Fashion Magazine Style */}
                <section className="pt-24 pb-20 text-center flex flex-col items-center">
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="flex items-center gap-2 mb-6 style-tag"
                    >
                        <Sparkles size={12} className="text-gold" />
                        <span>Curating Your Visual Identity</span>
                    </motion.div>

                    <motion.h1
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        className="text-6xl md:text-8xl font-display mb-8"
                    >
                        Find your next <br />
                        <span className="italic">style inspiration.</span>
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: 0.4 }}
                        className="text-xl text-gray-500 max-w-xl font-light mb-16"
                    >
                        Upload a photo of any outfit you love. Our AI stylist will instantly find similar pieces from our hand-picked collection.
                    </motion.p>
                </section>

                {/* Upload Section - Soft & Welcoming */}
                <section className="mb-32">
                    <UploadZone
                        onResults={setResults}
                        setIsSearching={setIsSearching}
                        setContext={setSearchContext}
                        onImageUpload={setUserImage}
                    />
                </section>

                {/* Results Section */}
                <AnimatePresence>
                    {(results.length > 0 || isSearching) && (
                        <section className="reveal-text">
                            <div className="flex flex-col md:flex-row md:items-end justify-between border-b border-sand pb-8 mb-12 gap-6">
                                <div>
                                    <h3 className="text-4xl font-display mb-2">Selected for you</h3>
                                    <p className="text-gray-400 font-light">Based on the aesthetic vectors of your inspiration</p>
                                </div>
                                <SmartStatus isSearching={isSearching} resultsCount={results.length} />
                            </div>

                            <ResultsGrid
                                results={results}
                                isSearching={isSearching}
                                onTryOn={setActiveTryOnProduct}
                            />
                        </section>
                    )}
                </AnimatePresence>
            </main>

            {/* Floating Stylist Button */}
            <div className="fixed bottom-10 right-10 z-50">
                <button
                    onClick={() => setShowAssistant(!showAssistant)}
                    className="flex items-center gap-3 bg-white border border-sand shadow-xl px-6 py-4 rounded-full text-gold hover:text-ink hover:border-gold transition-all active:scale-95 group"
                >
                    <Search size={20} />
                    <span className="font-accent text-[11px] tracking-widest hidden md:inline">Ask AI Stylist</span>
                    <div className="w-2 h-2 bg-gold rounded-full group-hover:animate-ping" />
                </button>
            </div>

            <ChatAssistant
                isOpen={showAssistant}
                onClose={() => setShowAssistant(false)}
                context={searchContext}
            />

            {/* VTON Modal */}
            {activeTryOnProduct && (
                <TryOnModal
                    product={activeTryOnProduct}
                    userImage={userImage}
                    onClose={() => setActiveTryOnProduct(null)}
                />
            )}

            {/* Timeless Footer */}
            <footer className="bg-white border-t border-sand py-24 px-8">
                <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-12">
                    <div className="col-span-1 md:col-span-2">
                        <h4 className="text-2xl font-display mb-6">Atelier AI</h4>
                        <p className="text-gray-400 max-w-xs font-light">
                            Leveraging advanced visual intelligence to make high-fashion discovery effortless and personal.
                        </p>
                    </div>
                    <div>
                        <h5 className="font-accent text-[11px] tracking-wider mb-6">Discovery</h5>
                        <ul className="space-y-4 text-sm text-gray-500 font-light">
                            <li><a href="#" className="hover:text-gold transition-colors">Style Search</a></li>
                            <li><a href="#" className="hover:text-gold transition-colors">Personal Wardrobe</a></li>
                            <li><a href="#" className="hover:text-gold transition-colors">Trends 2026</a></li>
                        </ul>
                    </div>
                    <div>
                        <h5 className="font-accent text-[11px] tracking-wider mb-6">Support</h5>
                        <ul className="space-y-4 text-sm text-gray-500 font-light">
                            <li><a href="#" className="hover:text-gold transition-colors">Shipping</a></li>
                            <li><a href="#" className="hover:text-gold transition-colors">Privacy Policy</a></li>
                            <li><a href="#" className="hover:text-gold transition-colors">Contact Us</a></li>
                        </ul>
                    </div>
                </div>
            </footer>
        </div>
    );
};

export default App;
