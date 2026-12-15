"use client";

import Image from "next/image";
import { useState } from "react";

export function ProductImage({src, alt, name}: {src: string; alt: string; name: string}) {
  const [failed, setFailed] = useState(false);

  return (
    <div className="product-image relative aspect-square overflow-hidden sm:aspect-[6/5] lg:aspect-[1/1.01]" data-slot="product-image">
      {failed ? <p className="absolute inset-0 grid place-content-center p-6 text-center text-2xl">{name}</p> : (
        <Image
          fill
          preload
          sizes="(min-width: 1100px) 560px, (min-width: 900px) 52vw, 95vw"
          alt={alt}
          src={src}
          onError={() => setFailed(true)}
          className="object-cover"
        />
      )}
    </div>
  );
}
