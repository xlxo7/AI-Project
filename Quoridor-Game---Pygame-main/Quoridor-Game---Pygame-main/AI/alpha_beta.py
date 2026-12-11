def alpha_beta(current_state, depth, is_AI_player1, is_AI_turn,
               alpha=float("-inf"), beta=float("inf"), heuristic="path"):
    # Terminal state
    if current_state.winner is not None:
        AI_player = (
            current_state.player1
            if is_AI_player1
            else current_state.player2
        )

        if current_state.winner == AI_player:
            return 100000 + depth

        return -100000 - depth

    if depth <= 0:
        return current_state.evaluate(is_AI_player1, heuristic)

    if is_AI_turn:
        initial_score = float("-inf")
    else:
        initial_score = float("inf")

    actions = current_state.get_legal_actions()

    if not actions:
        return current_state.evaluate(is_AI_player1, heuristic)

    for action in actions:
        cloned_state = current_state.clone()

        if not cloned_state.apply_action(action, verify_safety=False):
            continue

        score = alpha_beta(
            cloned_state,
            depth - 1,
            is_AI_player1,
            not is_AI_turn,
            alpha,
            beta,
            heuristic
        )

        if is_AI_turn:
            initial_score = max(initial_score, score)
            alpha = max(alpha, initial_score)

        else:
            initial_score = min(initial_score, score)
            beta = min(beta, initial_score)

        if alpha >= beta:
            break

    return initial_score
