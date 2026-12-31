/** @type {import('next').NextConfig} */
const nextConfig = {
  // Use standalone output in Linux/Docker builds (Windows without Developer Mode
  // blocks pnpm symlink replication inside .next/standalone).
  output: process.env.NEXT_OUTPUT_STANDALONE === "1" ? "standalone" : undefined,
  poweredByHeader: false,
  reactStrictMode: true,
};

export default nextConfig;
