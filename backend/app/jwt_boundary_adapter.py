"""Bridge the isolated cryptographic proof to the server authentication boundary."""
from dataclasses import dataclass
from app.auth_boundary import VerifiedIdentity
from app.jwt_verifier import JwtProof


@dataclass(frozen=True)
class JwtBoundaryAdapter:
    proof: JwtProof

    def verify(self, token: str) -> VerifiedIdentity:
        identity = self.proof.verify(token)
        return VerifiedIdentity(identity.issuer, identity.subject, identity.expires_at)
