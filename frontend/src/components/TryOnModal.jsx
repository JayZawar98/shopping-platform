import React, { useState } from 'react';
import { X, ArrowRight, Loader2, AlertCircle, Wand2 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { tryOnProduct } from '../api/vton';

export default function TryOnModal({ product, userImage, onClose }) {
    const [loading, setLoading] = useState(false);
    const [resultImage, setResultImage] = useState(null);
    const [error, setError] = useState(null);

    // Ensure we have a valid URL for the backend to download
    const getProductUrl = () => {
        if (!product.image) return '';
        if (product.image.startsWith('http')) return product.image;
        // Assuming backend is on port 8000 for local dev
        return `http://localhost:8000${product.image.startsWith('/') ? '' : '/'}${product.image}`;
    };

    const handleGenerate = async () => {
        if (!userImage) {
            setError("Please upload a photo of yourself first.");
            return;
        }

        setLoading(true);
        setError(null);
        setResultImage(null);

        try {
            const productUrl = getProductUrl();
            const response = await tryOnProduct(userImage, productUrl);

            if (response.result_url) {
                // Ensure result URL is absolute if it's relative
                const resultFullUrl = response.result_url.startsWith('http')
                    ? response.result_url
                    : `http://localhost:8000${response.result_url.startsWith('/') ? '' : '/'}${response.result_url}`;
                setResultImage(resultFullUrl);
            } else {
                setError("Failed to generate image.");
            }
        } catch (err) {
            console.error(err);
            setError("Virtual Try-On failed. Please try again later.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={overlayStyle}>
            <motion.div
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                className="glass-panel"
                style={modalStyle}
            >
                {/* Header */}
                <div style={headerStyle}>
                    <h2 style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text-primary)' }}>Virtual Fitting Room</h2>
                    <button onClick={onClose} style={closeBtnStyle}><X size={24} /></button>
                </div>

                <div style={bodyStyle}>
                    {!resultImage ? (
                        <div style={previewGridStyle}>
                            <div style={imageContainerStyle}>
                                {userImage ? (
                                    <img src={URL.createObjectURL(userImage)} alt="You" style={imgStyle} />
                                ) : (
                                    <div style={{ ...imgStyle, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f5f5f5' }}>
                                        <p style={{ color: '#999' }}>No Photo</p>
                                    </div>
                                )}
                                <p style={labelStyle}>Your Photo</p>
                            </div>

                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: '0.5rem' }}>
                                <div style={{
                                    width: '40px', height: '40px', borderRadius: '50%', background: 'var(--glass-surface)',
                                    display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid var(--glass-border)'
                                }}>
                                    <Wand2 size={20} color="var(--accent-primary)" />
                                </div>
                            </div>

                            <div style={imageContainerStyle}>
                                <img src={product.image} alt="Garment" style={imgStyle} />
                                <p style={labelStyle}>Selected Piece</p>
                            </div>
                        </div>
                    ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                            <div style={{ ...imageContainerStyle, width: '100%', maxWidth: '400px' }}>
                                <img src={resultImage} alt="Try On Result" style={{ ...imgStyle, height: 'auto', maxHeight: '500px' }} />
                                <p style={labelStyle}>Result</p>
                            </div>
                        </div>
                    )}

                    <div style={{ marginTop: '3rem', textAlign: 'center' }}>
                        {!resultImage && (
                            <button
                                onClick={handleGenerate}
                                disabled={loading}
                                className="btn-primary"
                                style={{
                                    width: '100%',
                                    opacity: loading ? 0.7 : 1,
                                    cursor: loading ? 'not-allowed' : 'pointer',
                                    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px'
                                }}
                            >
                                {loading ? (
                                    <>
                                        <Loader2 className="spin" size={20} />
                                        <span>Generating Fit (~30s)...</span>
                                    </>
                                ) : 'Try On Item'}
                            </button>
                        )}

                        {error && (
                            <div style={{
                                marginTop: '1.5rem', color: '#f87171', fontSize: '0.9rem',
                                background: 'rgba(239, 68, 68, 0.1)', padding: '1rem', borderRadius: 'var(--radius-sm)'
                            }}>
                                {error}
                            </div>
                        )}

                        {resultImage && (
                            <button
                                onClick={onClose}
                                className="btn-secondary"
                                style={{ marginTop: '1rem', width: '100%' }}
                            >
                                Close Fitting Room
                            </button>
                        )}
                    </div>
                </div>
            </motion.div>
            <style>{`
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .spin { animation: spin 1s linear infinite; }
      `}</style>
        </div>
    );
}

const overlayStyle = {
    position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
    backgroundColor: 'rgba(15, 23, 42, 0.8)', backdropFilter: 'blur(12px)',
    display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 2000
};

const modalStyle = {
    width: '100%', maxWidth: '700px',
    backgroundColor: 'rgba(15, 23, 42, 0.6)', // Extra darkness
};

const headerStyle = {
    padding: '1.5rem 2rem',
    borderBottom: '1px solid var(--glass-border)',
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
};

const closeBtnStyle = {
    background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-secondary)',
    transition: 'color 0.2s'
};

const bodyStyle = { padding: '3rem 2rem' };

const previewGridStyle = { display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: '1rem', alignItems: 'center' };

const imageContainerStyle = { textAlign: 'center' };

const imgStyle = {
    width: '100%', height: '240px', objectFit: 'cover',
    borderRadius: 'var(--radius-md)',
    border: '1px solid var(--glass-border)',
    boxShadow: '0 8px 30px rgba(0,0,0,0.3)'
};

const labelStyle = {
    marginTop: '1rem',
    fontSize: '0.9rem',
    color: 'var(--text-secondary)',
    fontWeight: 500
};
