import subprocess
import json
import os
from typing import Dict, List, Tuple
from pathlib import Path

class ZKRunner:
    def __init__(self, circom_path: str, snarkjs_path: str):
        self.circom_path = circom_path
        self.snarkjs_path = snarkjs_path
        self.circuit_path = Path("circom/BatchVoteVerifier.circom")
        self.zkey_path = Path("circom/zkey")

    def generate_proof(self, 
                      public_inputs: Dict,
                      private_inputs: Dict,
                      output_dir: str = "static") -> Tuple[str, str]:
        """Generate a zero-knowledge proof for a batch of votes."""
        # Create input.json for the circuit
        input_data = {
            "public": public_inputs,
            "private": private_inputs
        }
        
        input_path = Path(output_dir) / "input.json"
        with open(input_path, "w") as f:
            json.dump(input_data, f)

        # Run Circom to generate the witness
        subprocess.run([
            self.circom_path,
            str(self.circuit_path),
            "--r1cs",
            "--wasm",
            "-o", output_dir
        ], check=True)

        # Run SnarkJS to generate the proof
        subprocess.run([
            self.snarkjs_path,
            "groth16",
            "prove",
            str(self.zkey_path / "BatchVoteVerifier_final.zkey"),
            str(Path(output_dir) / "input.json"),
            str(Path(output_dir) / "proof.json"),
            str(Path(output_dir) / "public.json")
        ], check=True)

        # Read the generated proof and public inputs
        with open(Path(output_dir) / "proof.json") as f:
            proof = json.load(f)
        with open(Path(output_dir) / "public.json") as f:
            public = json.load(f)

        return proof, public

    def verify_proof(self, proof: Dict, public: List[str]) -> bool:
        """Verify a zero-knowledge proof."""
        # Save proof and public inputs to temporary files
        temp_dir = Path("static")
        with open(temp_dir / "proof.json", "w") as f:
            json.dump(proof, f)
        with open(temp_dir / "public.json", "w") as f:
            json.dump(public, f)

        # Run SnarkJS to verify the proof
        result = subprocess.run([
            self.snarkjs_path,
            "groth16",
            "verify",
            str(self.zkey_path / "BatchVoteVerifier_verification_key.json"),
            str(temp_dir / "public.json"),
            str(temp_dir / "proof.json")
        ], capture_output=True, text=True)

        return "OK" in result.stdout

    def generate_verification_key(self) -> Dict:
        """Generate the verification key for the circuit."""
        subprocess.run([
            self.snarkjs_path,
            "zkey",
            "export",
            "verificationkey",
            str(self.zkey_path / "BatchVoteVerifier_final.zkey"),
            str(self.zkey_path / "BatchVoteVerifier_verification_key.json")
        ], check=True)

        with open(self.zkey_path / "BatchVoteVerifier_verification_key.json") as f:
            return json.load(f) 