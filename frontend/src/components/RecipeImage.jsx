import { useEffect, useState } from "react";
import { API_BASE } from "../api/client";

const FALLBACK_IMAGE = "/images/fallback-plate.webp";

function resolveDirectSrc(imageUrl) {
  if (!imageUrl) return FALLBACK_IMAGE;
  if (imageUrl.startsWith("http://") || imageUrl.startsWith("https://")) {
    return imageUrl;
  }
  if (imageUrl.startsWith("/api/")) {
    return `${API_BASE}${imageUrl}`;
  }
  return imageUrl;
}

export default function RecipeImage({
  recipe = null,
  src = null,
  alt = "",
  variant = "card",
  eager = false,
  className = "",
}) {
  const rawUrl = src || recipe?.image_url || "";
  const isPrivateApiImage =
    recipe?.visibility === "private" && rawUrl.startsWith("/api/");

  const [blobState, setBlobState] = useState({ url: "", blobSrc: "" });
  const [failedUrl, setFailedUrl] = useState("");

  useEffect(() => {
    if (!isPrivateApiImage || !rawUrl) return undefined;

    let active = true;
    let objectUrl = "";
    const token = localStorage.getItem("andaaz_auth_token");
    fetch(`${API_BASE}${rawUrl}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch private image");
        return res.blob();
      })
      .then((blob) => {
        if (!active) return;
        objectUrl = URL.createObjectURL(blob);
        setBlobState({ url: rawUrl, blobSrc: objectUrl });
      })
      .catch(() => {
        if (active) setFailedUrl(rawUrl);
      });

    return () => {
      active = false;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [rawUrl, isPrivateApiImage]);

  const hasFailed = Boolean(rawUrl && failedUrl === rawUrl);
  const resolvedPrivate = blobState.url === rawUrl ? blobState.blobSrc : "";

  const finalSrc = hasFailed
    ? FALLBACK_IMAGE
    : isPrivateApiImage
      ? resolvedPrivate || FALLBACK_IMAGE
      : resolveDirectSrc(rawUrl);

  const label = alt || recipe?.recipe_name || "Traditional Indian dish";
  const variantClass =
    variant === "hero"
      ? "recipe-hero-photo"
      : variant === "hero-backdrop"
        ? "hero-backdrop-photo"
        : variant === "welcome"
          ? "welcome-photo"
          : "recipe-card-photo";

  return (
    <div className={`recipe-photo-frame ${variantClass} ${className}`.trim()}>
      <img
        src={finalSrc}
        alt={label}
        loading={eager ? "eager" : "lazy"}
        onError={() => {
          if (rawUrl && failedUrl !== rawUrl) {
            setFailedUrl(rawUrl);
          }
        }}
      />
    </div>
  );
}
