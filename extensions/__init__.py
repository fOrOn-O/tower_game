import types


def patch_method(obj, method_name, wrapper_fn):
    """替换实例方法。wrapper_fn 签名: (self, original_method, *args, **kwargs)
    original_method 是绑定方法，直接调用即可，不需要传 self。
    """
    original = getattr(obj, method_name)

    def patched(self, *args, **kwargs):
        def call_original(*a, **kw):
            return original(*a, **kw)
        return wrapper_fn(self, call_original, *args, **kwargs)

    setattr(obj, method_name, types.MethodType(patched, obj))


def install_all(game, settings):
    """按依赖顺序安装所有扩展"""
    from .tower_upgrade import install as install_upgrade
    from .tower_sell import install as install_sell
    from .pause_system import install as install_pause
    from .particle_effects import install as install_particles
    from .achievement import install as install_achievements
    from .enhanced_hud import install as install_hud

    install_pause(game, settings)
    install_particles(game, settings)
    install_achievements(game, settings)
    install_upgrade(game, settings)
    install_sell(game, settings)
    install_hud(game, settings)
