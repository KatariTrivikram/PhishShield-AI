import { ethers } from "hardhat";

async function main() {
  const ThreatRegistryFactory = await ethers.getContractFactory("ThreatRegistry");
  const threatRegistry = await ThreatRegistryFactory.deploy();

  await threatRegistry.waitForDeployment();

  console.log(`ThreatRegistry deployed to: ${await threatRegistry.getAddress()}`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
