import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles, CheckCircle2, Search } from 'lucide-react';

const SmartStatus = ({ isSearching, resultsCount }) => {
    return (
        <div className="flex items-center gap-6">
            {/* AI Stylist Status */}
            <div className="flex items-center gap-3 px-4 py-2 bg-white border border-sand rounded-xl shadow-sm">
                <div className="relative">
                    {isSearching ? (
                        <motion.div
                            animate={{ rotate: 360 }}
                            transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
                            className="text-gold"
                        >
                            <Sparkles size={16} />
                        </motion.div>
                    ) : (
                        <CheckCircle2 size={16} className="text-green-500" />
                    )}
                </div>
                <div className="flex flex-col">
                    <span className="text-[9px] font-accent tracking-widest text-gray-400 leading-none mb-1">STYLING_ENGINE</span>
                    <span className="text-[11px] font-semibold uppercase tracking-tight">
                        {isSearching ? 'Curating Collection...' : 'Sync Active'}
                    </span>
                </div>
            </div>

            {/* Catalog Info */}
            <div className="hidden md:flex items-center gap-3 px-4 py-2 bg-white border border-sand rounded-xl shadow-sm">
                <div className="text-gold opacity-50">
                    <Search size={16} />
                </div>
                <div className="flex flex-col">
                    <span className="text-[9px] font-accent tracking-widest text-gray-400 leading-none mb-1">BOUTIQUE_INDEX</span>
                    <span className="text-[11px] font-semibold uppercase tracking-tight">
                        {resultsCount > 0 ? `${resultsCount} Matches Found` : '12,042 Items'}
                    </span>
                </div>
            </div>
        </div>
    );
};

export default SmartStatus;
