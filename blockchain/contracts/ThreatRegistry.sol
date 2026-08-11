// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract ThreatRegistry {
    struct VerificationRecord {
        string verdict;
        uint256 timestamp;
        address submitter;
        bool exists;
    }

    mapping(bytes32 => VerificationRecord) public verifications;

    event VerificationSubmitted(
        bytes32 indexed indicatorHash,
        string verdict,
        uint256 timestamp
    );

    function submitVerification(bytes32 indicatorHash, string calldata verdict) external {
        verifications[indicatorHash] = VerificationRecord({
            verdict: verdict,
            timestamp: block.timestamp,
            submitter: msg.sender,
            exists: true
        });

        emit VerificationSubmitted(indicatorHash, verdict, block.timestamp);
    }

    function getVerification(bytes32 indicatorHash) external view returns (string memory verdict, uint256 timestamp, address submitter, bool exists) {
        VerificationRecord memory record = verifications[indicatorHash];
        return (record.verdict, record.timestamp, record.submitter, record.exists);
    }
}
