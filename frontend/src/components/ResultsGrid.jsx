import React from 'react';
import { motion } from 'framer-motion';
import { Heart, Plus, Search, Shirt } from 'lucide-react';

const ProductCard = ({ product, index, onTryOn }) => (
    <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: index * 0.1, ease: "easeOut" }}
        className="group flex flex-col atelier-card p-4 h-full"
    >
        <div className="relative aspect-[4/5] rounded-xl overflow-hidden mb-6 bg-paper">
            <img
                src={product.image}
                alt={product.name}
                className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
            />

            {/* Quick Actions */}
            <div className="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                <button className="w-10 h-10 bg-white shadow-xl rounded-full flex items-center justify-center text-gray-400 hover:text-gold transition-colors">
                    <Heart size={18} />
                </button>
                <button className="w-10 h-10 bg-white shadow-xl rounded-full flex items-center justify-center text-gray-400 hover:text-gold transition-colors">
                    <Plus size={18} />
                </button>
            </div>

            {/* VTON Toggle - Always visible if hovered, but more prominent */}
            <div className="absolute bottom-4 left-4 right-4 translate-y-2 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
                <button
                    onClick={(e) => { e.stopPropagation(); onTryOn && onTryOn(product); }}
                    className="w-full bg-gold/90 backdrop-blur-md text-white py-2 rounded-lg flex items-center justify-center gap-2 text-[10px] font-accent tracking-widest uppercase hover:bg-gold transition-colors shadow-lg"
                >
                    <Shirt size={14} />
                    Try On Now
                </button>
            </div>

            <div className="absolute inset-0 bg-black/5 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
        </div>

        <div className="flex flex-col flex-1 px-2">
            <div className="flex justify-between items-start mb-1">
                <h4 className="text-xl font-display group-hover:text-gold transition-colors truncate pr-4">
                    {product.name}
                </h4>
                <span className="font-main font-semibold text-sm">₹{product.price}</span>
            </div>

            <p className="text-gray-400 text-xs font-light mb-4">Curated Style Match</p>

            <div className="mt-auto flex items-center gap-2">
                <div className="flex-1 h-[1px] bg-sand" />
                <span className="nav-label text-[8px] opacity-40">Atelier ID: {1000 + product.id}</span>
            </div>
        </div>
    </motion.div>
);

const ResultsGrid = ({ results, isSearching, onTryOn }) => {
    if (isSearching) {
        return (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
                {[1, 2, 3, 4].map((i) => (
                    <div key={i} className="flex flex-col atelier-card p-4 animate-pulse">
                        <div className="aspect-[4/5] bg-sand/20 rounded-xl mb-6" />
                        <div className="h-6 w-3/4 bg-sand/20 rounded mb-2" />
                        <div className="h-4 w-1/4 bg-sand/20 rounded" />
                    </div>
                ))}
            </div>
        );
    }

    return (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
            {results.map((product, index) => (
                <ProductCard key={product.id} product={product} index={index} onTryOn={onTryOn} />
            ))}
        </div>
    );
};

export default ResultsGrid;
