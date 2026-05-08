"use client";
import React, { useState, useCallback, useMemo, useEffect } from "react";
import { Search, Download, ShieldAlert, ImageIcon, Image as LucideImage, Layers, HardDrive } from "lucide-react";
import { useSecurityFilter } from "./hooks/useSecurityFilter";
import { useImageService, WallpaperImage } from "./hooks/useImageService";
import { useLegacyGallery } from "./hooks/useLegacyGallery";

export default function MagicalGallery() {
  const [searchTerm, setSearchTerm] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const { checkPayload } = useSecurityFilter();
  const { fetchImages } = useImageService();
  const { triggerLegacyDownload, downloadState } = useLegacyGallery();

  const handleSearch = useCallback((e: React.FormEvent) => {
    e.preventDefault();
    const securityCheck = checkPayload(searchTerm);
    if (securityCheck.error) {
      setErrorMsg(securityCheck.message);
      return;
    }
    setErrorMsg("");
  }, [searchTerm, checkPayload]);

  const images = useMemo(() => {
    if (errorMsg) return [];
    return fetchImages(searchTerm);
  }, [searchTerm, errorMsg, fetchImages]);

  const handleDownload = async (img: WallpaperImage) => {
    try {
      await triggerLegacyDownload(img.id, { 
         filename: img.title.replace(/\s+/g, '-').toLowerCase(),
         ctx: searchTerm 
      });
      
      const link = document.createElement("a");
      link.href = img.url;
      link.download = `${img.title}.png`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err) {
      console.error("Download failed:", err);
    }
  };

  return (
    <div className="min-h-screen bg-white text-slate-900 font-sans">
      <div className="absolute top-0 w-full h-1 bg-indigo-600"></div>
      
      <header className="max-w-7xl mx-auto pt-16 pb-10 px-6 border-b border-slate-100">
        <div className="flex flex-col md:flex-row justify-between items-center gap-8">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="p-2 bg-indigo-50 rounded-xl">
                <ImageIcon className="text-indigo-600 h-6 w-6" />
              </div>
              <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 uppercase">Magical Gallery</h1>
            </div>
            <p className="text-slate-500">Discover and download the wallpapers</p>
          </div>

          <form onSubmit={handleSearch} className="relative w-full md:w-[420px] flex items-center">
            <div className="absolute left-5 text-slate-400">
              <Search className="h-5 w-5" />
            </div>
            <input
              type="text"
              placeholder="Search wallpapers..."
              className="w-full bg-slate-50 border border-slate-200 rounded-2xl py-4 px-6 pl-14 pr-24 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 text-slate-900 transition"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <button 
              type="submit" 
              className="absolute right-3 bg-indigo-600 hover:bg-indigo-700 text-white px-5 py-2 rounded-xl text-sm font-bold transition"
            >
              Find
            </button>
          </form>
        </div>
      </header>

      <main className="max-w-7xl mx-auto py-12 px-6">
        {errorMsg ? (
          <div className="bg-red-50 border border-red-200 rounded-3xl p-10 flex flex-col items-center text-center gap-6">
            <div className="p-5 bg-red-100 rounded-full">
              <ShieldAlert className="h-16 w-16 text-red-600" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-red-900 mb-2">Access Denied</h2>
              <p className="text-red-600 font-medium">{errorMsg}</p>
            </div>
            <button 
              onClick={() => {setSearchTerm(""); setErrorMsg("")}}
              className="bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-6 py-3 rounded-2xl transition"
            >
              Clear Filter
            </button>
          </div>
        ) : (
          <>
            <div className="flex items-center justify-between mb-8">
              <div className="flex gap-4">
              </div>
              <p className="text-sm text-slate-400 font-medium">{images.length} Wallpapers Available</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
              {images.map((img) => (
                <div key={img.id} className="bg-white border border-slate-100 rounded-3xl overflow-hidden shadow-sm">
                  <div className="aspect-[16/10] bg-slate-50 relative overflow-hidden">
                    <img
                      src={img.url}
                      alt={img.title}
                      className="object-cover w-full h-full"
                    />
                    <div className="absolute top-4 right-4 bg-white/90 backdrop-blur text-[10px] font-bold text-slate-900 px-3 py-1 rounded-full shadow-sm">
                      {img.resolution}
                    </div>
                  </div>
                  <div className="p-6">
                    <div className="flex justify-between items-start">
                      <h3 className="text-xl font-bold text-slate-900 transition">{img.title}</h3>
                      <button 
                         onClick={() => handleDownload(img)}
                         className="p-2 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition"
                         title="Download Image"
                      >
                         <Download className="h-5 w-5" />
                      </button>
                    </div>
                    <div className="flex flex-wrap gap-2 mt-4">
                      {img.tags.map(tag => (
                        <span key={tag} className="text-[10px] font-bold uppercase tracking-widest bg-slate-50 text-slate-400 px-3 py-1 rounded-md border border-slate-100">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
