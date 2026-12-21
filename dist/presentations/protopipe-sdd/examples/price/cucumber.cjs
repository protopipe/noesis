const options = {
  paths: ["features/price.feature"],
  require: ["features/steps/price.cjs"],
};

module.exports = {
  default: { ...options, worldParameters: { mode: "snapshot" } },
  live: { ...options, worldParameters: { mode: "live" } },
};
