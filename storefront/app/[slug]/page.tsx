import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ProductPage } from "@/components/product-page";
import { products } from "@/lib/products";

type RouteProps = {params: Promise<{slug: string}>};

export const dynamicParams = false;

export function generateStaticParams() {
  return products.map(({ slug }) => ({slug}));
}

export async function generateMetadata({params}: RouteProps): Promise<Metadata> {
  const {slug} = await params;
  const product = products.find((entry) => entry.slug === slug);
  return product ? {title: {absolute: product.name}, description: product.description} : {};
}

export default async function StorefrontRoute({params}: RouteProps) {
  const {slug} = await params;
  const product = products.find((entry) => entry.slug === slug);
  if (!product) notFound();
  return <ProductPage product={product} />;
}
