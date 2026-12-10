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


''' Converser models for OpenAI AI provider. '''

from . import __


# TODO: Python 3.12: Use type statement for aliases.
# TODO? Use typing.TypedDictionary.
AttributesDescriptor: __.typx.TypeAlias = __.cabc.Mapping[ str, __.typx.Any ]
ModelConfiguration: __.typx.TypeAlias = __.cabc.Mapping[ str, __.typx.Any ]
OpenAiControls: __.typx.TypeAlias = dict[ str, __.typx.Any ]
OpenAiMessage: __.typx.TypeAlias = dict[ str, __.typx.Any ]
OpenAiMessageContent: __.typx.TypeAlias = (
    str | list[ dict[ str, __.typx.Any ] ] )


class NativeMessageRefinementActions(
    __.enum.Enum
): # TODO: Python 3.11: StrEnum
    ''' Which action to perform on native message under refinement cursor. '''

    Retain      = 'retain'
    Merge       = 'merge'


class NativeSupervisorRoles( __.enum.Enum ):
    ''' Which role to use for supervisor instructions. '''

    System      = 'system'      # Default.
    Developer   = 'developer'   # Reasoning models. Late 2024 and beyond.


class Attributes( __.ConverserAttributes ):
    ''' Common attributes for OpenAI chat models. '''

    extra_tokens_for_actor_name: int = 0
    extra_tokens_per_message: int = 0
    honors_supervisor_instructions: bool = False
    native_supervisor_role: NativeSupervisorRoles = (
        NativeSupervisorRoles.System )
    supports_duplex_exchanges: bool = False

    @classmethod
    def from_descriptor(
        selfclass, descriptor: AttributesDescriptor
    ) -> __.typx.Self:
        args = __.accret.Dictionary(
            super( ).init_args_from_descriptor( descriptor ) )
        sdescriptor = descriptor.get( 'special', { } )
        for arg_name in (
            'extra-tokens-for-actor-name',
            'extra-tokens-per-message',
            'honors-supervisor-instructions',
            'supports-duplex-exchanges',
        ):
            arg = sdescriptor.get( arg_name )
            if None is arg: continue
            arg_name_ = arg_name.replace( '-', '_' )
            args[ arg_name_ ] = arg
        if 'native-supervisor-role' in sdescriptor:
            args[ 'native_supervisor_role' ] = (
                NativeSupervisorRoles(
                    sdescriptor[ 'native-supervisor-role' ] ) )
        return selfclass( **args )


class Model( __.ConverserModel ):
    ''' OpenAI chat model. '''

    attributes: Attributes

    @classmethod
    def from_descriptor(
        selfclass, client: __.Client, name: str, descriptor: ModelConfiguration
    ) -> __.typx.Self:
        args: __.NominativeArguments = __.accret.Dictionary(
            client = client, name = name )
        args[ 'attributes' ] = Attributes.from_descriptor( descriptor )
        return selfclass( **args )


class Conversers( __.immut.DataclassObject ):
    ''' Client-owned operations for OpenAI chat models. '''

    def nativize_controls(
        self, model: Model, controls: __.ControlsInstancesByName
    ) -> OpenAiControls:
        #assert self.model.name == controls[ 'model' ] # TODO: enable for -O
        args: OpenAiControls = dict( model = controls[ 'model' ] )
        args.update( {
            name.replace( '-', '_' ): value
            for name, value in controls.items( )
            if name in _control_names( model ) } )
        if model.attributes.supports_continuous_response:
            args[ 'stream' ] = True
        return args

    async def execute_invocation(
        self, model: Model, request: __.InvocationRequest
    ) -> __.MessageCanister:
        result = await request.invocation( )
        # Per invocation-data-contract: the provider envelope travels in
        # the opaque InvocationSupplement. Only this converser interprets
        # it; the application pairs results via the harness correlation_id.
        envelope = request.supplement.payload
        result_context = dict(
            name = envelope[ 'function' ][ 'name' ],
            role = 'tool',
            tool_call_id = envelope[ 'id' ] )
        from json import dumps
        message = dumps( result )
        canister = (
            __.ResultMessageCanister( )
            .add_content( message, mimetype = 'application/json' ) )
        canister.attributes.correlation_id = request.correlation_id
        canister.attributes.model_context = {
            'provider': model.provider.name,
            'model': model.name,
            'supplement': result_context,
        } # TODO? Immutable
        return canister

    def nativize_invocable(
        self, model: Model, invoker: __.Invoker
    ) -> __.typx.Any:
        return dict(
            name = invoker.name,
            description = invoker.invocable.__doc__,
            parameters = invoker.argschema )

    def nativize_invocables(
        self,
        model: Model,
        invokers: __.cabc.Iterable[ __.Invoker ],
    ) -> __.typx.Any:
        ''' Produces wire-shape tool declarations from application invokers.

            Per invocation-data-contract: invokers are normalized application
            entities; the nativized output is the OpenAI Chat Completions
            `tools` array shape. Provider-issued identifiers appear later, on
            the InvocationRequest supplement, not in the declaration. '''
        if not model.attributes.supports_invocations: return { }
        return { 'tools': [
            {   'type': 'function',
                'function': self.nativize_invocable( model, invoker ) }
            for invoker in invokers ] }

    def requests_from_canister(  # noqa: PLR0913
        self,
        model: Model,
        auxdata: __.CoreGlobals, *,
        supplements: __.accret.Dictionary[ str, __.typx.Any ],
        canister: __.MessageCanister,
        invocables: __.accret.Namespace,
        ignore_invalid_canister: bool = False,
    ) -> __.InvocationsRequests:
        # TODO: Provide supplements based on specification from invocable.
        supplements[ 'model' ] = model
        model_context = getattr( canister.attributes, 'model_context', { } )
        if model.provider.name != model_context.get( 'provider' ):
            if ignore_invalid_canister: return [ ]
            raise __.ProviderIncompatibilityError(
                provider = model.provider,
                entity_name = "foreign invocation requests" )
        requests = __.invocation_requests_from_canister(
            auxdata = auxdata,
            supplements = supplements,
            canister = canister,
            invocables = invocables,
            ignore_invalid_canister = ignore_invalid_canister )
        supplement = model_context.get( 'supplement', { } )
        if ( specifics := supplement.get( 'tool_calls' ) ):
            if len( requests ) != len( specifics ):
                raise __.InvocationRequestCountMismatch(
                    expected_count = len( specifics ),
                    received_count = len( requests ),
                    invocation_type = 'tool calls' )
            # Per invocation-data-contract: each provider envelope entry
            # (tool_call shape) is preserved as opaque InvocationSupplement
            # data on the corresponding InvocationRequest. Replace each
            # request so the envelope travels alongside the harness
            # correlation_id minted by InvocationRequest.from_descriptor.
            # Use a shallow copy of the envelope; the converser must not
            # retain external references to nested mutable data afterward.
            return tuple(
                __.dcls.replace(
                    request,
                    supplement = __.InvocationSupplement.from_mapping(
                        envelope ) )
                for request, envelope in zip(
                    requests, specifics, strict = True ) )
        return requests

    def nativize_messages_v0(
        self, model: Model, canisters: __.MessagesCanisters, supplements
    ) -> list[ OpenAiMessage ]:
        messages_pre: list[ OpenAiMessage ] = [ ]
        for canister in canisters:
            if _decide_exclude_message( model, canister ):
                continue
            message = _nativize_message( model, canister )
            messages_pre.append( message )
        # TODO: Move filters into '_refine_native_messages'.
        messages_pre = _filter_unmatched_tool_calls( messages_pre )
        messages_pre = _filter_stray_tool_results( messages_pre )
        return _refine_native_messages( model, messages_pre )

    def deserialize_data( self, model: Model, data: str ) -> __.typx.Any:
        data_format = model.attributes.format_preferences.response_data
        match data_format:
            case __.DataFormatPreferences.JSON:
                from ....codecs.json import loads
                return loads( data )
        raise __.ProviderDataFormatNoSupport(
            data_format.value, 'deserialize' )

    def serialize_data( self, model: Model, data: __.typx.Any ) -> str:
        data_format = model.attributes.format_preferences.request_data
        match data_format:
            case __.DataFormatPreferences.JSON:
                from json import dumps
                return dumps( data )
        raise __.ProviderDataFormatNoSupport(
            data_format.value, 'serialize' )

    async def count_text_tokens( self, model: Model, text: str ) -> int:
        from tiktoken import encoding_for_model, get_encoding
        try: encoding = encoding_for_model( model.name )
        # TODO? Warn about unknown model via callback.
        except KeyError: encoding = get_encoding( 'cl100k_base' )
        return len( encoding.encode( text ) )

    async def count_conversation_tokens_v0(
        self, model: Model, messages: __.MessagesCanisters, supplements
    ) -> int:
        # https://github.com/openai/openai-cookbook/blob/2e9704b3b34302c30174e7d8e7211cb8da603ca9/examples/How_to_count_tokens_with_tiktoken.ipynb
        from json import dumps
        tokens_per_message = model.attributes.extra_tokens_per_message
        tokens_for_actor_name = model.attributes.extra_tokens_for_actor_name
        tokens_count = 0
        for message in self.nativize_messages_v0(
                model, messages, supplements
        ):
            tokens_count += tokens_per_message
            for index, value in message.items( ):
                value_ = value if isinstance( value, str ) else dumps( value )
                tokens_count += await self.count_text_tokens( model, value_ )
                if 'name' == index: tokens_count += tokens_for_actor_name
        for invoker in supplements.get( 'invokers', ( ) ):
            tokens_count += (
                await self.count_text_tokens( model, dumps(
                    self.nativize_invocable( model, invoker ) ) ) )
            # TODO: Determine if metadata from multifunctions adds more tokens.
        return tokens_count

    async def converse_v0(
        self,
        model: Model,
        messages: __.MessagesCanisters,
        supplements,
        controls: __.ControlsInstancesByName,
        reactors, # TODO? Accept context manager with reactor functions.
    ):
        args = _prepare_client_arguments(
            service = self,
            model = model,
            messages = messages,
            supplements = supplements,
            controls = controls )
        client = model.client.produce_implement( )
        from openai import OpenAIError
        try: response = await client.chat.completions.create( **args )
        except OpenAIError as exc:
            raise __.ModelOperateFailure(
                model = model, operation = 'chat completion', cause = exc
            ) from exc
        should_stream = (
                model.attributes.supports_continuous_response
            and args.get( 'stream', True ) )
        if should_stream:
            return (
                await _process_iterative_response_v0(
                    model, response, reactors ) )
        return _process_complete_response_v0( model, response, reactors )


def _control_names( model: Model ) -> frozenset[ str ]:
    ''' Names of controls available to model. '''
    names: set[ str ] = set( )
    for control in model.attributes.controls:
        if isinstance( control, __.cabc.Mapping ):
            if name := control.get( 'name' ): names.add( name )
            continue
        names.add( control.name )
    return frozenset( names )


def _filter_unmatched_tool_calls(
    messages: list[ OpenAiMessage ]
) -> list[ OpenAiMessage ]:
    ''' Filters out tool calls which have no matching results. '''
    tool_result_ids = set( )
    for message in messages:
        if message.get( 'role' ) == 'tool' and 'tool_call_id' in message:
            tool_result_ids.add( message[ 'tool_call_id' ] )
    filtered_messages: list[ OpenAiMessage ] = [ ]
    for message in messages:
        if message.get( 'role' ) == 'assistant' and 'tool_calls' in message:
            kept = [ ]
            for call in message[ 'tool_calls' ]:
                if call.get( 'id' ) in tool_result_ids:
                    kept.append( call ) # noqa: PERF401
            if not kept: continue
            message_filtered = dict( message )
            message_filtered[ 'tool_calls' ] = kept
            filtered_messages.append( message_filtered )
        else:
            filtered_messages.append( message )
    return filtered_messages


def _filter_stray_tool_results(
    messages: list[ OpenAiMessage ]
) -> list[ OpenAiMessage ]:
    ''' Filters out tool call results which have no matching calls. '''
    valid_call_ids: set[ str ] = set( )
    for message in messages:
        if message.get( 'role' ) == 'assistant' and 'tool_calls' in message:
            for call in message[ 'tool_calls' ]:
                cid = call.get( 'id' )
                if cid is None: continue
                valid_call_ids.add( cid )
    filtered: list[ OpenAiMessage ] = [ ]
    for message in messages:
        if message.get( 'role' ) == 'tool':
            tid = message.get( 'tool_call_id' )
            if tid not in valid_call_ids: continue
        filtered.append( message )
    return filtered


def _canister_from_response_element( model, element ):
    # TODO: Appropriate error classes.
    if ( delta := hasattr( element, 'delta' ) ): message = element.delta
    else: message = element.message
    attributes = __.types.SimpleNamespace(
        behaviors = [ ],
        model_context = {
            'provider': model.provider.name,
            'client': model.client.name,
            'model': model.name,
        },
    )
    if message.content:
        content = '' if delta else message.content
        # TODO: Lookup MIME type from model response format preferences.
        mimetype = 'text/markdown'
        return (
            __.MessageRole.Assistant
            .produce_canister( attributes = attributes )
            .add_content( content, mimetype = mimetype ) )
    if message.tool_calls:
        attributes.invocation_data = [ ]
        return (
            __.MessageRole.Invocation
            .produce_canister( attributes = attributes ) )
    raise __.MessageRoleInvalidity(
        role = "empty message", context = "element conversion" )


def _collect_response_as_content_v0(
    model, indices, index, delta, reactors
):
    if not delta.content: return
    canister = indices.canisters[ index ]
    canister[ 0 ].data += delta.content
    reactors.updater( indices.references[ index ] )


def _collect_response_as_invocations_v0(
    model, indices, index, delta, reactors
):
    if not delta.tool_calls: return
    from collections import defaultdict
    if index not in indices.records:
        indices.records[ index ] = dict( tool_calls = [ ] )
    calls = indices.records[ index ][ 'tool_calls' ]
    for tool_call in delta.tool_calls:
        if tool_call.index == len( calls ):
            calls.append( {
                'type': 'function', 'function': defaultdict( str ) } )
        call = calls[ tool_call.index ]
        if tool_call.id: call[ 'id' ] = tool_call.id
        if tool_call.function:
            function = call[ 'function' ]
            if tool_call.function.name:
                function[ 'name' ] = tool_call.function.name
            if tool_call.function.arguments:
                function[ 'arguments' ] += tool_call.function.arguments


def _decide_exclude_message(
    model: Model, canister: __.MessageCanister
) -> bool:
    role = canister.role
    if not model.attributes.accepts_supervisor_instructions:  # noqa: SIM102
        if __.MessageRole.Supervisor is role: return True
    return False


def _merge_native_message(
    model: Model,
    anchor: OpenAiMessage,
    cursor: OpenAiMessage,
    indicate_elision: bool = False,
):
    if 'tool_calls' in anchor and 'tool_calls' in cursor:
        tool_calls = anchor[ 'tool_calls' ]
        tool_calls.extend( cursor[ 'tool_calls' ] )
    if 'content' not in anchor or 'content' not in cursor: return
    anchor_content = anchor[ 'content' ]
    if isinstance( anchor_content, str ):
        anchor_content = [ { 'type': 'text', 'text': anchor_content } ]
        anchor[ 'content' ] = anchor_content
    cursor_content = cursor[ 'content' ]
    if isinstance( cursor_content, str ):
        cursor_content = [ { 'type': 'text', 'text': cursor_content } ]
        cursor[ 'content' ] = cursor_content
    anchor_role = anchor[ 'role' ]
    match anchor_role:
        case 'assistant': elision_role = 'user'
        case _: elision_role = 'assistant'
    if indicate_elision:
        join_content = [ {
            'type': 'text',
            'text': f"... <elided {elision_role} response> ..."
        } ]
        anchor_content.extend( join_content )
    anchor_content.extend( cursor_content )
    # TODO? Merge multiple texts into single one.
    # TODO? Error if refusal message part encountered.


def _nativize_assistant_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    content: OpenAiMessageContent
    context = { 'role': 'assistant' }
    content = _nativize_message_content( model, canister )
    if hasattr( canister.attributes, 'invocation_data' ):
        context = _nativize_invocation_message( model, canister )
        if ( extra_content := context.pop( 'content', None ) ):
            if isinstance( content, str ):
                content = "{content_0}\n\n{content_f}".format(
                    content_0 = content, content_f = extra_content )
            else: content.append( { 'type': 'text', 'text': extra_content } )
    return dict( content = content, **context )


def _nativize_document_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    context = { 'role': 'user' }
    content = '\n\n'.join( (
        '## Supplemental Information ##', canister[ 0 ].data ) )
    return dict( content = content, **context )


def _nativize_invocation_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    attributes = canister.attributes
    content: OpenAiMessageContent
    context = { 'role': 'assistant' }
    model_context = getattr( attributes, 'model_context', { } ).copy( )
    supplement = model_context.get( 'supplement', { } )
    supports_invocations = (
            model.attributes.supports_invocations
        and model.provider.name == model_context.get( 'provider' )
        and 'tool_calls' in supplement )
    if (    supports_invocations
        and ( calls := supplement.get( 'tool_calls', ( ) ) )
    ): supports_invocations = all( 'id' in call for call in calls )
    if not supports_invocations:
        # TODO? Customizable elision text.
        content = '(Note: Functions invocation elided from conversation.)'
        return dict( content = content, **context )
    # Per invocation-data-contract: round-trip the provider supplement as
    # opaque payload onto the wire message. The supplement carries the
    # provider-issued tool_call IDs that the same-provider replay path
    # depends on; the application never inspects it.
    context.update( supplement )
    return context


def _nativize_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    role = canister.role
    match role:
        case __.MessageRole.Assistant:
            return _nativize_assistant_message( model, canister )
        case __.MessageRole.Document:
            return _nativize_document_message( model, canister )
        case __.MessageRole.Invocation:
            return _nativize_invocation_message( model, canister )
        case __.MessageRole.Result:
            return _nativize_result_message( model, canister )
        case __.MessageRole.Supervisor:
            return _nativize_supervisor_message( model, canister )
        case __.MessageRole.User:
            return _nativize_user_message( model, canister )
    raise __.ProviderIncompatibilityError(
        provider = model.provider, entity_name = f"role {role.value!r}" )


def _nativize_message_content(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessageContent:
    # TODO: Handle audio and image contents.
    match len( canister ):
        case 0: return ''
        case 1: return canister[ 0 ].data
        case _:
            # Build multipart message.
            return [
                { 'type': 'text', 'text': getattr( content, 'data' ) }
                for content in canister ]


def _nativize_result_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    attributes = canister.attributes
    content: OpenAiMessageContent
    context = { 'role': 'user' }
    model_context = getattr( attributes, 'model_context', { } ).copy( )
    supports_invocations = (
            model.attributes.supports_invocations
        and model.provider.name == model_context[ 'provider' ] )
    # Per invocation-data-contract: the supplement on the canister is the
    # provider-originated result envelope and is the source of truth for
    # same-provider replay. Copy before adding wire-only keys so the
    # canister attribute stays byte-stable across re-emission.
    supplement: __.cabc.Mapping[ str, __.typx.Any ] = (
        dict( model_context[ 'supplement' ] ) )
    if supports_invocations:
        supplement = dict( supplement, role = 'tool' )
        supports_invocations = 'tool_call_id' in supplement
    if not supports_invocations:
        content = '\n\n'.join( (
            '## Functions Invocation Result ##', canister[ 0 ].data ) )
        return dict( content = content, **context )
    context.update( supplement )
    content = _nativize_message_content( model, canister )
    return dict( content = content, **context )


def _nativize_supervisor_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    content: OpenAiMessageContent
    if model.attributes.honors_supervisor_instructions:
        role = model.attributes.native_supervisor_role.value
    else: role = 'user' # TODO? Add 'name' field to indicate supervisor.
    context = { 'role': role }
    content = _nativize_message_content( model, canister )
    return dict( content = content, **context )


def _nativize_supplements_v0(
    service: Conversers, model: Model, supplements
):
    nomargs = { }
    if 'invokers' in supplements:
        nomargs.update( service.nativize_invocables(
            model, supplements[ 'invokers' ] ) )
    return nomargs


def _nativize_user_message(
    model: Model, canister: __.MessageCanister
) -> OpenAiMessage:
    content: OpenAiMessageContent
    context = { 'role': 'user' }
    content = _nativize_message_content( model, canister )
    return dict( content = content, **context )


def _prepare_client_arguments(
    service: Conversers,
    model: Model,
    messages: __.MessagesCanisters,
    supplements,
    controls: __.ControlsInstancesByName,
) -> dict[ str, __.typx.Any ]:
    controls_native = service.nativize_controls( model, controls )
    supplements_native = _nativize_supplements_v0(
        service, model, supplements )
    messages_native = service.nativize_messages_v0(
        model, messages, supplements )
    return dict(
        messages = messages_native, **supplements_native, **controls_native )


def _postprocess_response_canisters( model, indices, reactors ):
    # TODO: Callbacks support for response arrays.
    for index, canister in indices.canisters.items( ):
        if index: continue
        if not ( record := indices.records.get( index ) ): continue
        canister.attributes.model_context[ 'supplement' ] = record
        if 'tool_calls' in record:
            invocation_data = _reconstitute_invocations( record )
        else: invocation_data = None
        if invocation_data:
            canister.attributes.invocation_data = invocation_data
        reactors.updater( indices.references[ index ] )


def _mapping_from_sdk_or_mapping(
    value: __.typx.Any,
) -> dict[ str, __.typx.Any ]:
    ''' Best-effort plain dict from a Mapping or Pydantic-like SDK object.

        Serialization methods are invoked without swallowing failures: a
        broken ``model_dump`` / ``to_dict`` must surface. When those
        methods are absent, returns empty so callers can use attribute
        fallback (non-Mapping SDK-shaped stubs).
    '''
    if isinstance( value, __.cabc.Mapping ): return dict( value )
    if value is None: return { }
    for method_name in ( 'model_dump', 'to_dict' ):
        method = getattr( value, method_name, None )
        if not callable( method ): continue
        dumped = method( )
        if isinstance( dumped, __.cabc.Mapping ): return dict( dumped )
    return { }


def _function_mapping_from_tool_call(
    tool_call: __.typx.Any,
    payload: dict[ str, __.typx.Any ],
) -> dict[ str, str ]:
    ''' Extracts ``{name, arguments}`` from payload or SDK attributes. '''
    function_raw = payload.get( 'function' )
    if function_raw is None:
        function_raw = getattr( tool_call, 'function', None )
    function = _mapping_from_sdk_or_mapping( function_raw )
    if not function and function_raw is not None:
        function = {
            'name': getattr( function_raw, 'name', '' ) or '',
            'arguments': getattr( function_raw, 'arguments', '' ) or '',
        }
    return {
        'name': str( function.get( 'name', '' ) or '' ),
        'arguments': str( function.get( 'arguments', '' ) or '' ),
    }


def _nativize_tool_call_mapping(
    tool_call: __.typx.Any,
) -> dict[ str, __.typx.Any ]:
    ''' Coerces an OpenAI tool_call SDK object or mapping to a plain dict.

        Streaming builds plain dicts (``_collect_response_as_invocations_v0``).
        Complete responses yield Pydantic SDK objects
        (``ChatCompletionMessageFunctionToolCall`` in openai>=2.x) that are
        not ``Mapping`` and are not subscriptable. Supplement storage and
        ``_reconstitute_invocations`` require the stream dict shape
        ``{id, type, function: {name, arguments}}`` with ``arguments`` as the
        wire JSON string. Prefer ``model_dump`` / ``to_dict`` when present;
        fall back to attribute access. Opaque supplement contract is
        preserved: provider ids stay in the envelope, never become harness
        correlation ids. (``todos/providers/9``)
    '''
    payload = _mapping_from_sdk_or_mapping( tool_call )
    if not payload:
        payload = {
            'id': getattr( tool_call, 'id', '' ) or '',
            'type': getattr( tool_call, 'type', 'function' ) or 'function',
        }
    return {
        'id': payload.get( 'id', '' ) or '',
        'type': payload.get( 'type', 'function' ) or 'function',
        'function': _function_mapping_from_tool_call( tool_call, payload ),
    }


def _process_complete_response_v0( model, response, reactors ):
    # TODO? Collect usage stats.
    indices = __.create_response_indices( )
    indices.canisters.update( {
        element.index: _canister_from_response_element( model, element )
        for element in response.choices } )
    # SDK tool_calls -> stream-equivalent plain dicts (todos/providers/9).
    indices.records.update( {
        element.index: dict(
            tool_calls = [
                _nativize_tool_call_mapping( tool_call )
                for tool_call in element.message.tool_calls
            ] )
        for element in response.choices if element.message.tool_calls } )
    # TODO: Callbacks support for response arrays.
    indices.references.update( {
        index: reactors.allocator( canister ) for index, canister
        in indices.canisters.items( ) if not index } )
    _postprocess_response_canisters( model, indices, reactors )
    return indices.references[ 0 ]


async def _process_iterative_response_v0( model, response, reactors ):
    # TODO? Collect usage stats.
    indices = __.create_response_indices( )
    async for segment in response:
        for element in segment.choices:
            try:
                _process_iterative_response_element_v0(
                    model, indices, element, reactors )
            except Exception:
                for reference in indices.references.values( ):
                    reactors.deallocator( reference )
                raise
    _postprocess_response_canisters( model, indices, reactors )
    # TODO: Callbacks support for response arrays.
    return indices.references[ 0 ]


def _process_iterative_response_element_v0(
    model, indices, element, reactors
):
    delta = element.delta
    if not (
        delta.content or delta.tool_calls
    ): return # Fast forward until we know response species.
    if ( index := element.index ) not in indices.canisters:
        indices.canisters[ index ] = canister = (
            _canister_from_response_element( model, element ) )
        indices.references[ index ] = reactors.allocator( canister )
    canister = indices.canisters[ index ]
    if index: return # TODO: Callbacks support for response arrays.
    if delta.tool_calls:
        _collect_response_as_invocations_v0(
            model, indices, index, delta, reactors )
    elif delta.content:
        _collect_response_as_content_v0(
            model, indices, index, delta, reactors )


def _reconstitute_invocations( record ):
    ''' Produces normalized invocation records from wire-shape tool calls.

        Per invocation-data-contract: writes durable descriptors with
        ``name``, ``arguments``, harness-minted ``correlation_id``, and
        ``processor`` for application consumption. Provider envelope data
        (id, type) travels only in ``model_context.supplement`` for
        same-provider replay and is never used as ``correlation_id``. '''
    from json import loads
    invocations = record[ 'tool_calls' ]
    invocations_ = [ ]
    for invocation in invocations:
        function = invocation[ 'function' ]
        invocations_.append( dict(
            name = function[ 'name' ],
            arguments = loads( function[ 'arguments' ] ),
            correlation_id = __.produce_invocation_correlation_id( ),
            processor = __.InvocationProcessor.Application.value,
        ) )
    return invocations_


def _refine_native_assistant_message(
    model: Model, anchor: OpenAiMessage, cursor: OpenAiMessage
) -> NativeMessageRefinementActions:
    anchor_role = anchor[ 'role' ]
    cursor_role = cursor[ 'role' ]
    anchor_name = anchor.get( 'name' )
    cursor_name = cursor.get( 'name' )
    if anchor_role == cursor_role and anchor_name == cursor_name:
        _merge_native_message(
            model, anchor, cursor, indicate_elision = True )
        return NativeMessageRefinementActions.Merge
    return NativeMessageRefinementActions.Retain


def _refine_native_message(
    model: Model, anchor: OpenAiMessage, cursor: OpenAiMessage
) -> NativeMessageRefinementActions:
    # TODO: Appropriate error classes.
    anchor_role = anchor[ 'role' ]
    match anchor_role:
        case 'assistant':
            return _refine_native_assistant_message( model, anchor, cursor )
        case 'developer' | 'system':
            return NativeMessageRefinementActions.Retain
        case 'tool':
            return _refine_native_tool_message( model, anchor, cursor )
        case 'user':
            return _refine_native_user_message( model, anchor, cursor )
    raise __.MessageRoleInvalidity(
        anchor_role, "message refinement" )


def _refine_native_messages(
    model: Model, messages_pre: list[ OpenAiMessage ]
) -> list[ OpenAiMessage ]:
    anchor = None
    messages: list[ OpenAiMessage ] = [ ]
    for message_pre in messages_pre:
        cursor = dict( message_pre )
        if not anchor:
            anchor = cursor
            continue
        action = _refine_native_message( model, anchor, cursor )
        match action:
            case NativeMessageRefinementActions.Merge: continue
        messages.append( anchor )
        anchor = cursor
    if anchor: messages.append( anchor )
    return messages


def _refine_native_tool_message(
    model: Model, anchor: OpenAiMessage, cursor: OpenAiMessage
) -> NativeMessageRefinementActions:
    # TODO: Appropriate error classes.
    cursor_role = cursor[ 'role' ]
    if 'function' == cursor_role:
        raise __.MessageRefinementFailure(
            issue_type = 'mixed', detected_role = cursor_role )
    return NativeMessageRefinementActions.Retain


def _refine_native_user_message(
    model: Model, anchor: OpenAiMessage, cursor: OpenAiMessage
) -> NativeMessageRefinementActions:
    # TODO: Appropriate error classes.
    anchor_role = anchor[ 'role' ]
    cursor_role = cursor[ 'role' ]
    anchor_name = anchor.get( 'name' )
    cursor_name = cursor.get( 'name' )
    if anchor_role == cursor_role and anchor_name == cursor_name:
        _merge_native_message(
            model, anchor, cursor, indicate_elision = True )
        return NativeMessageRefinementActions.Merge
    return NativeMessageRefinementActions.Retain
