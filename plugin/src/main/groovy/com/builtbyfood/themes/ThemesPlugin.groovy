package com.builtbyfood.themes

import com.morpheusdata.core.Plugin
import com.morpheusdata.views.HandlebarsRenderer
import groovy.util.logging.Slf4j

/**
 * Morpheus Themes (v0.11.1)
 *
 * 1. Ships i18n/messages.properties with gomorpheus.label.theme.<code> for every theme pack, so
 *    the built-in User Settings > Theme dropdown can list the custom themes. Each user picks their
 *    own theme there (user.active_theme); nobody else is affected.
 * 2. A small per-user "Effects" switch on pages using a theme that has effects (snow, scanlines…).
 *    The choice is kept in that user's browser (localStorage), never on the server.
 *
 * The themes themselves are built and registered by themectl.py on the appliance.
 */
@Slf4j
class ThemesPlugin extends Plugin {

    static final String VERSION = '0.11.1'

    @Override
    String getCode() { return 'morpheus-themes' }

    @Override
    void initialize() {
        // Must be first (renderer before any provider), as in vm-folders and gfs2-rescue.
        this.renderer = new HandlebarsRenderer()

        this.name        = 'Morpheus Themes'
        this.description = 'Names the custom UI themes for User Settings > Theme; per-user effects switch; in-browser theme builder'
        this.author      = 'Travis DeLuca'
        this.version     = VERSION

        registerProvider(new ThemesEffectsSwitchProvider(this, morpheus))
        log.info("Morpheus Themes ${VERSION} initialized")
    }

    Boolean hasCustomRenderer() { return true }

    @Override
    void onDestroy() {}
}
