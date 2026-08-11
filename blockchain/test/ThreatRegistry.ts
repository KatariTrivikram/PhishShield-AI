import { expect } from "chai";
import { ethers } from "hardhat";
import { ThreatRegistry } from "../typechain-types";
import { HardhatEthersSigner } from "@nomicfoundation/hardhat-ethers/signers";

describe("ThreatRegistry", function () {
  let threatRegistry: ThreatRegistry;
  let owner: HardhatEthersSigner;
  let otherAccount: HardhatEthersSigner;

  beforeEach(async function () {
    [owner, otherAccount] = await ethers.getSigners();
    const ThreatRegistryFactory = await ethers.getContractFactory("ThreatRegistry");
    threatRegistry = await ThreatRegistryFactory.deploy();
  });

  it("Should submit a verification and retrieve it correctly", async function () {
    const indicatorHash = ethers.id("http://malicious.com");
    const verdict = "malicious";

    const tx = await threatRegistry.submitVerification(indicatorHash, verdict);
    const receipt = await tx.wait();
    
    // Check block timestamp
    const block = await ethers.provider.getBlock(receipt!.blockNumber);

    const record = await threatRegistry.getVerification(indicatorHash);
    expect(record.verdict).to.equal(verdict);
    expect(record.timestamp).to.equal(block?.timestamp);
    expect(record.submitter).to.equal(owner.address);
    expect(record.exists).to.be.true;
  });

  it("Should emit VerificationSubmitted event", async function () {
    const indicatorHash = ethers.id("http://malicious-event.com");
    const verdict = "malicious";

    await expect(threatRegistry.submitVerification(indicatorHash, verdict))
      .to.emit(threatRegistry, "VerificationSubmitted")
      .withArgs(indicatorHash, verdict, (val: any) => true); // accept any timestamp
  });

  it("Should return non-existent state for unknown hash", async function () {
    const unknownHash = ethers.id("http://unknown.com");
    const record = await threatRegistry.getVerification(unknownHash);
    
    expect(record.verdict).to.equal("");
    expect(record.timestamp).to.equal(0);
    expect(record.submitter).to.equal(ethers.ZeroAddress);
    expect(record.exists).to.be.false;
  });
});
