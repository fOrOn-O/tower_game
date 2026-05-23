SELL_REFUND = 0.6


def install(game, settings):
    def handle_right_click(pos):
        import main
        if game.state != "playing" or pos[0] >= main.GAME_WIDTH:
            return
        for tower in reversed(game.towers):
            if main.distance(tower.pos, pos) <= 34:
                base_cost = game._tower_base_cost(tower.kind) if hasattr(game, "_tower_base_cost") else main.TOWER_TYPES.get(tower.kind, {}).get("cost", 60)
                refund = int(getattr(tower, 'total_invested', base_cost) * SELL_REFUND)
                game.money += refund
                game.towers.remove(tower)
                if getattr(game, "_selected_tower_for_upgrade", None) is tower:
                    game._selected_tower_for_upgrade = None
                game.status_text = f"出售防御塔，返还 {refund} 金币"
                return

    game.handle_right_click = handle_right_click
