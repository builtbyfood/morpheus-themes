package com.builtbyfood.themes

import com.morpheusdata.core.AbstractGlobalUIComponentProvider
import com.morpheusdata.core.MorpheusContext
import com.morpheusdata.core.Plugin
import com.morpheusdata.model.Account
import com.morpheusdata.model.User
import com.morpheusdata.views.HTMLResponse
import com.morpheusdata.views.ViewModel
import groovy.util.logging.Slf4j

/**
 * Morpheus Themes (v0.11.0) — puts a small inline, nonced script on every page (hbs/themesEffectsSwitch).
 * The script applies the user's saved effects choice before first paint and, on themes whose CSS
 * declares --mt-fx, shows a small switch in the bottom-left corner. Nothing is sent to the server.
 */
@Slf4j
class ThemesEffectsSwitchProvider extends AbstractGlobalUIComponentProvider {

    Plugin plugin
    MorpheusContext morpheusContext

    ThemesEffectsSwitchProvider(Plugin plugin, MorpheusContext morpheusContext) {
        this.plugin = plugin
        this.morpheusContext = morpheusContext
    }

    @Override String getCode() { return 'morpheus-themes-effects-switch' }
    @Override String getName() { return 'Morpheus Themes Effects Switch' }
    @Override Plugin getPlugin() { return plugin }
    @Override MorpheusContext getMorpheus() { return morpheusContext }
    @Override Boolean show(User user, Account account) { return true }

    @Override
    HTMLResponse renderTemplate(User user, Account account) {
        try {
            ViewModel<Map> model = new ViewModel<>()
            model.object = [version: ThemesPlugin.VERSION]
            return getRenderer().renderTemplate('hbs/themesEffectsSwitch', model)
        } catch (e) {
            log.error("Morpheus Themes switch failed: ${e.message}", e)
            return HTMLResponse.success('')
        }
    }
}
