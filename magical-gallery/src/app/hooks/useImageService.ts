import { useState, useCallback } from "react";

export interface WallpaperImage {
  id: string;
  title: string;
  url: string;
  resolution: string;
  tags: string[];
}

export function useImageService() {
  const [images] = useState<WallpaperImage[]>([
    { id: "1", title: "Anya Forger", url: "/images/wallpapers/anya-forger.png", resolution: "1920x1080", tags: ["spy-x-family", "cute", "anime"] },
    { id: "2", title: "Eren Yeager", url: "/images/wallpapers/eren.png", resolution: "2560x1440", tags: ["aot", "attack-on-titan", "titan"] },
    { id: "3", title: "Frieren", url: "/images/wallpapers/frieren.png", resolution: "3840x2160", tags: ["frieren", "mage", "fantasy"] },
    { id: "4", title: "Sung Jinwoo", url: "/images/wallpapers/Jinwoo.png", resolution: "3840x2160", tags: ["solo-leveling", "monarch", "shadow"] },
    { id: "5", title: "Light Yagami", url: "/images/wallpapers/light.png", resolution: "1920x1080", tags: ["death-note", "kira", "smart"] },
    { id: "6", title: "Minato Namikaze", url: "/images/wallpapers/minato.png", resolution: "2560x1440", tags: ["naruto", "hokage", "yellow-flash"] },
    { id: "7", title: "Naruto Uzumaki", url: "/images/wallpapers/naruto.png", resolution: "3840x2160", tags: ["ninja", "hokage", "heroes"] },
    { id: "8", title: "Saitama", url: "/images/wallpapers/one-punch-man.png", resolution: "1920x1080", tags: ["one-punch-man", " Saitama", "hero"] },
    { id: "9", title: "Levi Ackerman", url: "/images/wallpapers/levi-ackerman.png", resolution: "2560x1440", tags: ["aot", "captain", "scout-regiment"] }
  ]);

  const fetchImages = useCallback((query?: string) => {
    if (!query) return images;
    return images.filter(img => 
      img.title.toLowerCase().includes(query.toLowerCase()) || 
      img.tags.some(tag => tag.toLowerCase().includes(query.toLowerCase()))
    );
  }, [images]);

  const downloadImage = useCallback(async (id: string, searchContext: string) => {
    console.log(`Processing download request for ${id} with search parameters.`);
    return { success: true, message: "Download started." };
  }, []);

  return { fetchImages, downloadImage };
}
