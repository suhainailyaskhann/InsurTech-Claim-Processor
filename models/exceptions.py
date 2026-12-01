class InvalidClaimAmountError(Exception):
    """Raised when a claim amount is zero or negative."""
    pass


class PolicyExpiredException(Exception):
    """Raised when a claim is filed against an expired policy."""
    pass


class DuplicateClaimIDError(Exception):
    """Raised when a claim is submitted with an ID that already exists."""
    pass


class ClaimNotFoundError(Exception):
    """Raised when a searched Claim ID does not exist in the system."""
    pass