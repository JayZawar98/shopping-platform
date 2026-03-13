import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Camera, Image as ImageIcon, X, Loader2, Sparkles } from 'lucide-react';
import axios from 'axios';

const UploadZone = ({ onResults, setIsSearching, setContext, onImageUpload }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [selectedImage, setSelectedImage] = useState(null);
    const fileInputRef = useRef(null);

    const handleFile = (file) => {
        if (file && file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = (e) => setSelectedImage(e.target.result);
            reader.readAsDataURL(file);
            handleSearch(file);
            if (onImageUpload) onImageUpload(file);
        }
    };

    const handleSearch = async (file) => {
        setIsSearching(true);
        onResults([]);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('k', 12);

        try {
            const response = await axios.post('/api/v2/search', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });

            const mappedResults = response.data.results.map(item => ({
                id: item.id,
                name: item.name,
                price: item.price || (item.metadata ? item.metadata.price : "0"),
                image: `/static/images/${item.image_path.replace(/^\//, '')}`,
                score: item.final_score
            }));

            onResults(mappedResults);
            if (setContext) {
                console.log("Setting Context:", response.data.detected_attributes);
                setContext({
                    embedding: response.data.query_embedding,
                    attributes: response.data.detected_attributes
                });
            }
        } catch (error) {
            console.error("Search failed:", error);
        } finally {
            setIsSearching(false);
        }
    };

    return (
        <div className="relative">
            <motion.div
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={(e) => { e.preventDefault(); setIsDragging(false); handleFile(e.dataTransfer.files[0]); }}
                onClick={() => fileInputRef.current.click()}
                className={`atelier-card min-h-[400px] flex flex-col items-center justify-center cursor-pointer p-12 transition-all duration-500 overflow-hidden ${isDragging ? 'bg-paper border-gold border-dashed scale-[1.01]' : 'bg-white border-sand hover:border-gold'
                    }`}
            >
                <input
                    type="file"
                    ref={fileInputRef}
                    className="hidden"
                    accept="image/*"
                    onChange={(e) => handleFile(e.target.files[0])}
                />

                <AnimatePresence mode="wait">
                    {!selectedImage ? (
                        <motion.div
                            key="empty"
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0 }}
                            className="text-center flex flex-col items-center"
                        >
                            <div className="w-20 h-20 bg-paper rounded-full flex items-center justify-center text-gold mb-8">
                                <Camera size={32} strokeWidth={1.5} />
                            </div>
                            <h3 className="text-3xl font-display mb-4">Add your inspiration</h3>
                            <p className="text-gray-400 font-light mb-10 max-w-sm">
                                Drag an image file here or click to browse. We'll find pieces with a similar aesthetic.
                            </p>
                            <span className="btn-atelier text-[10px]">Select Image</span>
                        </motion.div>
                    ) : (
                        <motion.div
                            key="preview"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="w-full h-full flex flex-col md:flex-row gap-12 items-center"
                        >
                            <div className="w-full md:w-1/2 aspect-[4/5] rounded-xl overflow-hidden shadow-2xl border border-sand">
                                <img src={selectedImage} className="w-full h-full object-cover" alt="Source" />
                            </div>

                            <div className="w-full md:w-1/2 flex flex-col gap-8 text-left">
                                <div className="flex items-center gap-4">
                                    <div className="w-12 h-12 rounded-full border border-gold flex items-center justify-center">
                                        <Loader2 size={20} className="animate-spin text-gold" />
                                    </div>
                                    <div>
                                        <h4 className="text-2xl font-display">Analyzing Style</h4>
                                        <p className="text-gray-400 text-sm font-light uppercase tracking-wider">Identifying aesthetic markers...</p>
                                    </div>
                                </div>

                                <div className="space-y-6">
                                    {[
                                        { label: "Detected Palette", value: "Identifying Color Profile" },
                                        { label: "Fabric Texture", value: "Analyzing Pattern Density" },
                                        { label: "Aesthetic Core", value: "Computing Visual Vectors" }
                                    ].map((item, id) => (
                                        <div key={id} className="group">
                                            <div className="flex justify-between items-end mb-2">
                                                <span className="nav-label text-[9px]">{item.label}</span>
                                                <span className="text-sm italic">{item.value}</span>
                                            </div>
                                            <div className="w-full h-[1px] bg-sand relative overflow-hidden">
                                                <motion.div
                                                    initial={{ x: "-100%" }}
                                                    animate={{ x: "0%" }}
                                                    transition={{ duration: 2 + id, repeat: Infinity, ease: "easeInOut" }}
                                                    className="absolute inset-0 bg-gold opacity-30"
                                                />
                                            </div>
                                        </div>
                                    ))}
                                </div>

                                <button
                                    onClick={(e) => { e.stopPropagation(); setSelectedImage(null); }}
                                    className="text-gray-400 hover:text-ink transition-colors flex items-center gap-2 text-xs font-accent uppercase tracking-widest mt-4"
                                >
                                    Remove and retry <X size={14} />
                                </button>
                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>
            </motion.div>

            {/* Background Accent Lines */}
            <div className="absolute -z-10 -top-20 -left-20 w-80 h-80 bg-gold/5 rounded-full blur-[100px]" />
            <div className="absolute -z-10 -bottom-20 -right-20 w-80 h-80 bg-ink/5 rounded-full blur-[100px]" />
        </div>
    );
};

export default UploadZone;
