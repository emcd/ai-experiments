# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


''' GUI layouts with Panel widgets.

    Based on experience with Bokeh/Panel and GUI layout, in general, the
    following guidance should be considered:

    * Do not use height and width policies except where necessary. Excessive
      policy use can lead to hard-to-debug display behaviors.

    * Use constant sizes only for small elements. These serve as the basis for
      consistent sizing on a larger scale.

    * The 'max' height policy needs both 'height' and 'max_height' to be
      effective. Similarly for the 'max' width policy.

    * Prefer margins over padding for greater control. '''


# ruff: noqa: F401


from panel.layout import Card, Column, HSpacer, Row
from panel.pane import Markdown
from panel.widgets import (
    Button,
    Checkbox,
    FloatSlider,
    IntSlider,
    LoadingSpinner,
    MultiChoice,
    Select,
    StaticText,
    TextInput,
    Toggle,
)

from .classes import (
    AdaptiveTextArea,
    CompactSelector,
    EventsInterceptor,
    MenuObjects,
)

from ._layout_shared import (
    _action_button_attributes,
    _icon_button_attributes,
    _message_column_width_attributes,
    _message_header_attributes,
    sizes,
)
from ._message_layouts import (
    conversation_message_common_layout,
    invocation_message_layout,
    json_conversation_message_layout,
    plain_conversation_message_layout,
    rich_conversation_message_layout,
)


conversation_container_names = (
    'conversation_control',
    'conversation_history',
    'system_prompts',
    'user_prompts',
)


dashboard_layout = {
    'dashboard': dict(
        component_class = Row,
        contains = [
            'column_conversations_manager',
            'interpolant_conversation_control',
            'interpolant_conversation_history',
            'interpolant_modal_area',
            'interpolant_system_prompts',
            'interpolant_user_prompts',
        ],
        virtual = True,
    ),
    # Need indirection to assign containers rather than copy component arrays
    # to prevent shared ownership visibility issues.
    'interpolant_conversation_control': dict(
        component_class = Row,
        component_arguments = dict( width_policy = 'max' ),
        interpolant_id = 'right',
    ),
    'interpolant_conversation_history': dict(
        component_class = Row,
        component_arguments = dict( width_policy = 'max' ),
        interpolant_id = 'main',
    ),
    'interpolant_modal_area': dict(
        component_class = Row,
        component_arguments = dict( width_policy = 'max' ),
        interpolant_id = 'modal',
    ),
    'interpolant_system_prompts': dict(
        component_class = Row,
        component_arguments = dict( width_policy = 'max' ),
        interpolant_id = 'top',
    ),
    'interpolant_user_prompts': dict(
        component_class = Row,
        component_arguments = dict( width_policy = 'max' ),
        interpolant_id = 'bottom',
    ),
}

conversations_manager_layout = {
    'column_conversations_manager': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'max', width_policy = 'max',
            # TODO: Use width of container.
            max_width = sizes.sidebar_width_max,
            width = sizes.sidebar_width_max,
        ),
        contains = [
            'button_create_conversation',
            'button_upgrade_conversations',
            'button_remove_orphans',
            'column_conversations_indicators',
        ],
        interpolant_id = 'left',
    ),
    'button_create_conversation': dict(
        component_class = Button,
        component_arguments = dict(
            name = '🆕 New Conversation',
            button_type = 'light',
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_create_conversation' ),
    ),
    'button_upgrade_conversations': dict(
        component_class = Button,
        component_arguments = dict(
            name = '🔃 Upgrade Conversations',
            button_type = 'light',
            visible = False,
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_upgrade_conversations' ),
    ),
    'button_remove_orphans': dict(
        component_class = Button,
        component_arguments = dict(
            name = '🔃 Remove Orphans',
            button_type = 'light',
            visible = False,
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_remove_orphans' ),
    ),
    'column_conversations_indicators': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'min', width_policy = 'max',
        )
    ),
}
dashboard_layout.update( conversations_manager_layout )

system_prompts_layout = {
    'column_system_prompts': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            # TODO: Use style variable instead for theming.
            styles = { 'background': 'WhiteSmoke' },
        ),
        contains = [
            'row_system_prompt',
            'row_functions_prompt',
        ],
    ),
    'row_system_prompt': dict(
        component_class = Row,
        component_arguments = dict( visible = False ),
        contains = [
            'spacer_left_system_prompt',
            'row_system_prompt_header',
            'column_system_prompt',
            'spacer_right_system_prompt',
        ],
    ),
    'spacer_left_system_prompt': dict( component_class = HSpacer ),
    'row_system_prompt_header': dict(
        component_class = Row,
        component_arguments = dict( **_message_header_attributes ),
        contains = [ 'toggle_system_prompt_active', ],
    ),
    'toggle_system_prompt_active': dict(
        component_class = Toggle,
        component_arguments = dict(
            # TODO: Set icon instead of name.
            name = '📏', value = True, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_system_prompt_active' ),
    ),
    'column_system_prompt': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            **_message_column_width_attributes,
        ),
        contains = [
            'row_system_prompt_selection',
            'row_system_prompt_variables',
            'text_system_prompt',
        ],
    ),
    'row_system_prompt_selection': dict(
        component_class = Row,
        contains = [
            'selector_system_prompt',
            'toggle_system_prompt_display',
        ],
    ),
    'selector_system_prompt': dict(
        component_class = Select,
        component_arguments = dict(
            options = [ 'General Conversation' ],
            value = 'General Conversation',
            align = 'center',
        ),
        event_functions = dict( value = 'on_select_system_prompt' ),
        populator_function = 'populate_supervisor_prompts_selector',
    ),
    'toggle_system_prompt_display': dict(
        component_class = Toggle,
        component_arguments = dict(
            name = '\N{Eye}\uFE0F', value = False, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_system_prompt_display' ),
    ),
    'row_system_prompt_variables': dict(
        component_class = Row,
        persistence_functions = dict(
            save = (
                'save_prompt_variables', dict( species = 'supervisor' ) ),
            restore = (
                'restore_prompt_variables', dict( species = 'supervisor' ) ),
        ),
    ),
    'text_system_prompt': dict(
        component_class = Markdown,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            visible = False,
        ),
    ),
    'spacer_right_system_prompt': dict( component_class = HSpacer ),
    'row_functions_prompt': dict(
        component_class = Row,
        component_arguments = dict( visible = False ),
        contains = [
            'spacer_left_functions_prompt',
            'row_functions_prompt_header',
            'column_functions_prompt',
            'spacer_right_functions_prompt',
        ],
    ),
    'spacer_left_functions_prompt': dict( component_class = HSpacer ),
    'row_functions_prompt_header': dict(
        component_class = Row,
        component_arguments = dict( **_message_header_attributes ),
        contains = [ 'toggle_functions_active', ],
    ),
    'toggle_functions_active': dict(
        component_class = Toggle,
        component_arguments = dict(
            # TODO: Set icon instead of name.
            name = '🧰', value = True, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_functions_active' ),
    ),
    'column_functions_prompt': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            **_message_column_width_attributes,
        ),
        contains = [
            'multichoice_functions',
            'row_function_options',
            'column_functions_json',
            'column_provider_tools_disabled',
        ],
    ),
    'column_provider_tools_disabled': dict(
        # Per OpenSpec define-invocation-data-contract section 3.2:
        # Provider invokers are reserved for future provider-native tools
        # whose supersession is server-side. When the policy resolves to
        # ``include``, this column carries the disabled-row rendering
        # with explanatory tooltip so users can see Provider tools without
        # being able to select them into a chat turn. Default visibility
        # is False; ``update_invocations_prompt`` flips it when the
        # effective policy is ``include``.
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            visible = False,
        ),
    ),
    'multichoice_functions': dict(
        component_class = MultiChoice,
        component_arguments = dict(
            placeholder = 'Please click to select invocables.',
            delete_button = True,
            width_policy = 'max',
        ),
        event_functions = dict( value = 'on_select_invocables' ),
    ),
    # TODO: Remove 'checkbox_elide_function_history'.
    'row_function_options': dict(
        component_class = Row,
        contains = [
            'toggle_functions_display',
            'checkbox_auto_functions',
            'checkbox_elide_function_history',
            'checkbox_deduplicate_invocations',
            'toggle_provider_native_tools_policy',
        ],
    ),
    'toggle_provider_native_tools_policy': dict(
        # Per OpenSpec define-invocation-data-contract section 3.2
        # (Three-Layer Tool-Source Model): per-conversation opt-in for
        # the Provider processor visibility seam. A three-state ``Select``
        # is used (not a ``Toggle``) because the seam needs an explicit
        # ``inherit`` sentinel so a fresh conversation does not
        # silently override the global ``provider_native_tools_policy``
        # default. ``inherit`` defers to the global; ``include`` /
        # ``exclude`` override. Persisted via the existing
        # collect_conversation/inject_conversation machinery on the
        # layout's ``value`` attribute path. The ``on_select_provider_
        # native_tools_policy`` event handler refreshes the disabled
        # column and persists the conversation when the user picks a
        # value. No migration code change.
        component_class = Select,
        component_arguments = dict(
            name = 'Provider tools',
            options = [ 'inherit', 'include', 'exclude' ],
            value = 'inherit',
        ),
        event_functions = dict(
            value = 'on_select_provider_native_tools_policy' ),
    ),
    'toggle_functions_display': dict(
        component_class = Toggle,
        component_arguments = dict(
            name = '\N{Eye}\uFE0F', value = False, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_functions_display' ),
    ),
    'checkbox_auto_functions': dict(
        component_class = Checkbox,
        component_arguments = dict(
            name = 'Automatic Function Execution',
            value = True,
            align = 'center',
        ),
    ),
    'checkbox_elide_function_history': dict(
        component_class = Checkbox,
        component_arguments = dict(
            name = 'Function History Elision',
            value = False,
            align = 'center',
            visible = False,
        ),
    ),
    'checkbox_deduplicate_invocations': dict(
        component_class = Checkbox,
        component_arguments = dict(
            name = 'Deduplicate Results',
            value = True,
            align = 'center',
        ),
    ),
    'column_functions_json': dict(
        component_class = Column,
        component_arguments = dict( visible = False ),
    ),
    'spacer_right_functions_prompt': dict( component_class = HSpacer ),
}

conversation_history_layout = {
    'column_conversation_history': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
        ),
        persistence_functions = dict(
            save = 'save_conversation_messages',
            restore = 'restore_conversation_messages',
        ),
    ),
}

user_prompts_layout = {
    'column_user_prompts': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            # TODO: Use style variable instead for theming.
            styles = { 'background': 'White' },
        ),
        contains = [ 'row_conversation_status', 'row_user_prompts' ],
    ),
    'row_conversation_status': dict(
        component_class = Row,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
        ),
        contains = [
            'spacer_left_conversation_status',
            'spinner_ai_progress',
            'text_conversation_status',
            'spacer_right_conversation_status',
        ],
    ),
    'spacer_left_conversation_status': dict( component_class = HSpacer ),
    'spinner_ai_progress': dict(
        component_class = LoadingSpinner,
        component_arguments = dict(
            size = 40,
            value = False,
            visible = False,
        ),
        persist = False,
    ),
    'text_conversation_status': dict(
        component_class = StaticText,
        component_arguments = dict( name = 'Status', visible = False ),
        persist = False,
    ),
    'spacer_right_conversation_status': dict( component_class = HSpacer ),
    'row_user_prompts': dict(
        component_class = Row,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
        ),
        contains = [
            'spacer_left_user_prompts',
            'row_user_prompts_header',
            'column_user_prompt',
            'spacer_right_user_prompts',
        ],
    ),
    'spacer_left_user_prompts': dict( component_class = HSpacer ),
    'row_user_prompts_header': dict(
        component_class = Row,
        component_arguments = dict( **_message_header_attributes ),
        contains = [ 'selector_user_prompt_class', ],
    ),
    'selector_user_prompt_class': dict(
        component_class = CompactSelector,
        component_arguments = dict(
            options = {
                'freeform': '\N{Lower Left Ballpoint Pen}\uFE0F',
                'canned': '🥫'
            },
            value = 'freeform',
            align = 'center',
            height = sizes.icon_button_height,
            width = sizes.icon_button_width,
            height_policy = 'fixed', width_policy = 'fixed',
        ),
        event_functions = dict( value = 'on_select_user_prompt_class' ),
    ),
    'column_user_prompt': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            **_message_column_width_attributes,
        ),
        contains = [
            'column_canned_prompt',
            'column_freeform_prompt',
            'row_actions',
        ],
    ),
    'column_canned_prompt': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            visible = False,
        ),
        contains = [
            'row_canned_prompt_selection',
            'row_canned_prompt_variables',
            'text_canned_prompt',
        ],
    ),
    'row_canned_prompt_selection': dict(
        component_class = Row,
        contains = [
            'selector_canned_prompt',
            'toggle_canned_prompt_display',
            'button_canned_prompt',
        ],
    ),
    'selector_canned_prompt': dict(
        component_class = Select,
        component_arguments = dict(
            options = [ 'Recap: General Conversation' ],
            value = 'Recap: General Conversation',
            align = 'center',
        ),
        event_functions = dict( value = 'on_select_canned_prompt' ),
        populator_function = 'populate_canned_prompts_selector',
    ),
    'toggle_canned_prompt_display': dict(
        component_class = Toggle,
        component_arguments = dict(
            name = '\N{Eye}\uFE0F', value = False, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_canned_prompt_display' ),
    ),
    'button_canned_prompt': dict(
        component_class = Button,
        component_arguments = dict(
            name = '\N{Lower Left Ballpoint Pen}\uFE0F',
            **_icon_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_uncan_prompt' ),
    ),
    'row_canned_prompt_variables': dict(
        component_class = Row,
    ),
    'text_canned_prompt': dict(
        component_class = Markdown,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            visible = False,
        ),
    ),
    'column_freeform_prompt': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
        ),
        contains = [ 'text_freeform_prompt' ],
    ),
    'text_freeform_prompt': dict(
        component_class = AdaptiveTextArea,
        component_arguments = dict(
            placeholder = 'Enter message here...',
            height_policy = 'auto', width_policy = 'max',
            max_height = 240, height = 48,
            max_width = sizes.prompt_width, width = sizes.prompt_width,
        ),
        event_functions = dict(
            content_update_event = 'on_change_freeform_prompt',
            submission_event = 'on_submit_freeform_prompt',
        ),
    ),
    # TODO? Convert to column and place to right of prompts column.
    'row_actions': dict(
        component_class = Row,
        contains = [
            'button_chat',
            'toggle_summarize', # TODO: Rename to 'toggle_compactify'.
            'button_search',
        ],
    ),
    'button_chat': dict(
        component_class = Button,
        component_arguments = dict(
            name = '💬 Chat',
            disabled = True,
            button_type = 'primary',
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_chat' ),
    ),
    'toggle_summarize': dict(
        component_class = Toggle,
        component_arguments = dict(
            name = '\N{Compression}\uFE0F', value = False,
            **_icon_button_attributes,
        ),
    ),
    'button_search': dict(
        component_class = Button,
        component_arguments = dict(
            name = '🔍 Search',
            disabled = True,
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_search' ),
    ),
    'spacer_right_user_prompts': dict( component_class = HSpacer ),
}

conversation_control_layout = {
    'column_conversation_control': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'max', width_policy = 'max',
            styles = { 'padding': f"{sizes.standard_margin}px" },
            # TODO: Use width of container.
            max_width = sizes.sidebar_width_max, # min_width = 192,
            width = sizes.sidebar_width_max,
        ),
        # TODO: Dynamically-generated sections for each kind of model:
        #       chat completion, picture generation, text-to-speech, etc...
        contains = [
            'card_conversation',
            'card_vectorstore_textual',
            'text_autoscroll_status',
            'text_clipboard_export',
        ],
    ),
    'card_conversation': dict(
        component_class = Card,
        component_arguments = dict(
            title = 'Conversation Model',
            height_policy = 'auto', width_policy = 'max',
        ),
        contains = [
            'selector_provider',
            'selector_model',
            'slider_temperature',
            'slider_responses_count',
            'text_tokens_total',
        ],
    ),
    'selector_provider': dict(
        # TODO: selector_provider_client
        component_class = Select,
        component_arguments = dict(
            name = 'Provider',
        ),
        event_functions = dict( value = 'on_select_provider' ),
        populator_function = 'populate_providers_selector',
    ),
    'selector_model': dict(
        component_class = Select,
        component_arguments = dict( name = 'Model' ),
        event_functions = dict( value = 'on_select_model' ),
        populator_function = 'populate_models_selector',
    ),
    'slider_temperature': dict(
        component_class = FloatSlider,
        component_arguments = dict(
            name = 'Temperature',
            start = 0, end = 2, step = 0.1, value = 0,
        ),
    ),
    'slider_responses_count': dict(
        component_class = IntSlider,
        component_arguments = dict(
            name = 'Responses Count',
            start = 1, end = 3, step = 1, value = 1,
        ),
    ),
    'text_tokens_total': dict(
        component_class = StaticText,
        component_arguments = dict( name = 'Token Counter', value = '0', ),
        persist = False,
    ),
    'card_vectorstore_textual': dict(
        component_class = Card,
        component_arguments = dict(
            title = 'Textual Vector Database',
            collapsed = True,
            height_policy = 'auto', width_policy = 'max',
        ),
        contains = [
            'selector_vectorstore',
            'slider_documents_count',
        ],
    ),
    'selector_vectorstore': dict(
        component_class = Select,
        component_arguments = dict(
            name = 'Vector Store',
        ),
        populator_function = 'populate_vectorstores_selector',
    ),
    'slider_documents_count': dict(
        component_class = IntSlider,
        component_arguments = dict(
            name = 'Number of Documents',
            start = 0, end = 5, step = 1, value = 3,
        ),
        event_functions = dict( value = 'on_adjust_documents_count' ),
    ),
    'text_autoscroll_status': dict(
        component_class = TextInput,
        component_arguments = dict( value = 'automatic', visible = False ),
        javascript_cb_generator = 'generate_document_autoscroller',
        persist = False,
    ),
    # Hack because of how Panel and Javascript interact.
    'text_clipboard_export': dict(
        component_class = TextInput,
        component_arguments = dict( visible = False ),
        javascript_cb_generator = 'generate_message_copier',
        persist = False,
    ),
}

conversation_indicator_layout = {
    'column_indicator': dict(
        component_class = Column,
        # TODO: Add row for labels.
        contains = [ 'row_indicator' ],
    ),
    'row_indicator': dict(
        component_class = Row,
        contains = [ 'column_title', 'interceptor_actions' ],
    ),
    'column_title': dict(
        component_class = Column,
        contains = [ 'text_title', 'column_title_edit' ],
    ),
    'text_title': dict(
        component_class = Markdown,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            max_width = sizes.sidebar_width_max,
            width = sizes.sidebar_width_max,
        ),
    ),
    'column_title_edit': dict(
        component_class = EventsInterceptor,
        component_arguments = dict(
            visible = False,
        ),
        contains = [
            'text_title_edit',
            'row_title_edit_actions',
        ],
        #javascript_cb_generator = 'generate_title_edit_focus',
    ),
    'text_title_edit': dict(
        component_class = TextInput,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            max_width = sizes.sidebar_width_max - 2 * sizes.standard_margin,
            width = sizes.sidebar_width_max - 2 * sizes.standard_margin,
        ),
    ),
    'row_title_edit_actions': dict(
        component_class = Row,
        contains = [
            'button_title_edit_submit',
            'button_title_edit_cancel',
        ],
    ),
    'button_title_edit_submit': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Submit',
            button_type = 'primary',
            **_action_button_attributes,
        ),
        event_functions = dict(
            on_click = 'on_click_title_edit_submit'
        ),
    ),
    'button_title_edit_cancel': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Cancel',
            button_type = 'default',
            **_action_button_attributes,
        ),
        event_functions = dict(
            on_click = 'on_click_title_edit_cancel'
        ),
    ),
    'interceptor_actions': dict(
        component_class = EventsInterceptor,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'min',
            styles = {
                'padding': f"{sizes.element_margin}px",
                'position': 'absolute',
                'right': f"{sizes.standard_margin}px",
                'top': f"{sizes.standard_margin}px",
                'z-order': '25',
            },
            visible = False,
        ),
        contains = [ 'menu_actions' ],
    ),
    'menu_actions': dict(
        component_class = MenuObjects,
        contains = [
            'button_title_edit',
            'button_title_regenerate',
            'button_labels_edit',
            'button_delete',
        ],
    ),
    'button_title_edit': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Edit Title',
            icon = 'edit', icon_size = sizes.icon_size,
            button_type = 'light',
            **( _action_button_attributes | dict( width_policy = 'max' ) ),
        ),
        event_functions = dict( on_click = 'on_click_title_edit' ),
    ),
    'button_title_regenerate': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Regenerate Title',
            icon = 'reload', icon_size = sizes.icon_size,
            button_type = 'light',
            visible = False,
            **( _action_button_attributes | dict( width_policy = 'max' ) ),
        ),
        event_functions = dict( on_click = 'on_click_title_regenerate' ),
    ),
    'button_labels_edit': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Edit Labels',
            icon = 'bookmark-edit', icon_size = sizes.icon_size,
            button_type = 'light',
            **( _action_button_attributes | dict( width_policy = 'max' ) ),
        ),
    ),
    'button_delete': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Delete',
            icon = 'trash', icon_size = sizes.icon_size,
            button_type = 'danger',
            **( _action_button_attributes | dict( width_policy = 'max' ) ),
        ),
        event_functions = dict( on_click = 'on_click_delete_conversation' ),
    ),
}
