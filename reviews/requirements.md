# SpecTrace acceptance

Determine whether one exact device can replace another at a specified position with unchanged board and firmware. Evaluate both independently. A positive decision requires complete documented support for the candidate in every declared mode. A negative guarantee margin is a failure of documented fit, not a prediction of observed malfunction. Hardware qualification is a separate question.

Checks must cover fit, pinout, operating envelopes, loaded logic levels, topology, timing, protocol, startup and unpowered behavior. Include tolerances, shared quantities, exact variant, guaranteed limits, conditions and source locators. Typical, simulated and absolute ratings cannot guarantee operation. Missing, conflicting and crossing evidence must block support. New or changed restrictions include ones absent from old citations. Persist history and permit model-free verification.

The synthetic trigger-buffer documents and board are a closed specification. The reference contract is in sync.json. Bulletin E1 changes one propagation limit. The user needs the limiting requirement and the one-coordinate boundary if it exists. This is a bounded review of the deterministic core, independent of the in-progress application and model interfaces.
