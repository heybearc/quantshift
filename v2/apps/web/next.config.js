/** @type {import("next").NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  allowedDevOrigins: ["127.0.0.1"],
  agentRules: false,
  experimental: {
    agentUpgrade: false,
  },
};

module.exports = nextConfig;
