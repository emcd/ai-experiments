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


''' Converser models for Anthropic AI provider. '''


from . import __

# TODO: Revisit caching. May need notion of keepalive chat completions
#       to maintain cache warmth when user is formulating a long response.


# TODO: Python 3.12: Use type statement for aliases.
# TODO? Use typing.TypedDictionary.
AnthropicControls: __.typx.TypeAlias = dict[ str, __.typx.Any ]
AnthropicMessage: __.typx.TypeAlias = dict[ str, __.typx.Any ]
AnthropicMessageContent: __.typx.TypeAlias = (
    str | list[ dict[ str, __.typx.Any ] ] )
AttributesDescriptor: __.typx.TypeAlias = __.cabc.Mapping[ str, __.typx.Any ]
ModelConfiguration: __.typx.TypeAlias = __.cabc.Mapping[ str, __.typx.Any ]


class NativeMessageRefinementActions(
    __.enum.Enum
): # TODO: Python 3.11: StrEnum
    ''' Which action to perform on native message under refinement cursor. '''

    Retain      = 'retain'
    Merge       = 'merge'


class Attributes( __.ConverserAttributes ):
    ''' Common attributes for Anthropic chat models. '''

    supports_computer_use: bool = False

    @classmethod
    def from_descriptor(
        selfclass, descriptor: AttributesDescriptor
    ) -> __.typx.Self:
        args = __.accret.Dictionary(
            super( ).init_args_from_descriptor( descriptor ) )
        sdescriptor = descriptor.get( 'special', { } )
        for arg_name in (
            'supports-computer-use',
        ):
            arg = sdescriptor.get( arg_name )
            if None is arg: continue
            arg_name_ = arg_name.replace( '-', '_' )
            args[ arg_name_ ] = arg
        return selfclass( **args )


class Model( __.ConverserModel ):
    ''' Anthropic chat model. '''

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
    ''' Client-owned operations for Anthropic chat models. '''

    def nativize_controls(
        self, model: Model, controls: __.ControlsInstancesByName
    ) -> AnthropicControls:
        # TODO: https://docs.anthropic.com/en/api/rate-limits#updated-rate-limits
        #       Cap max tokens by per-tier rate limits.
        #       (Need to add tier awareness and custom configs.)
        #assert model.name == controls[ 'model' ] # TODO: enable for -O
        args: AnthropicControls = dict(
            max_tokens = model.attributes.tokens_limits.per_response,
            model = model.name )
        args.update( {
            name.replace( '-', '_' ): value
            for name, value in controls.items( )
            if name in _control_names( model ) } )
        #if model.attributes.supports_continuous_response:
        #    args[ 'stream' ] = True
        return args

    async def execute_invocation(
        self, model: Model, request: __.InvocationRequest
    ) -> __.MessageCanister:
        result = await request.invocation( )
        # Per invocation-data-contract: the provider envelope travels in
        # the opaque InvocationSupplement. Only this converser interprets
        # it; the application pairs results via the harness correlation_id.
        envelope = request.supplement.payload
        result_context = {
            'tool_use_id': envelope[ 'id' ], 'type': 'tool_result' }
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
        # TODO: return type: anthropic.types.ToolParam
        return dict(
            name = invoker.name,
            description = invoker.invocable.__doc__,
            input_schema = invoker.argschema )

    def nativize_invocables(
        self,
        model: Model,
        invokers: __.cabc.Iterable[ __.Invoker ],
    ) -> __.typx.Any:
        ''' Produces wire-shape tool declarations from application invokers.

            Per invocation-data-contract: invokers are normalized application
            entities; the nativized output is the Anthropic Messages `tools`
            array shape. Provider-issued identifiers appear later, on the
            InvocationRequest supplement, not in the declaration. '''
        # TODO: return type: list[ anthropic.types.ToolParam ]
        tools = [
            self.nativize_invocable( model, invoker )
            for invoker in invokers ]
        # Note: Caching of invocables is not worth it in sporadic
        #       conversational contexts. Only worthwhile when tools are being
        #       continuously shared by multiple conversational contexts.
        #if tools: tools[ -1 ][ 'cache_control' ] = { 'type': 'ephemeral' }
        return dict( tools = tools )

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
        specifics = supplement.get( 'tool_use', [ ] )
        if len( requests ) != len( specifics ):
            raise __.InvocationRequestCountMismatch(
                expected_count = len( specifics ),
                received_count = len( requests ),
                invocation_type = 'tool use' )
        # Per invocation-data-contract: each provider envelope entry
        # (tool_use shape) is preserved as opaque InvocationSupplement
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

    def nativize_messages_v0(
        self, model: Model, canisters: __.MessagesCanisters, supplements
    ) -> list[ AnthropicMessage ]:
        # TODO: return type: list[ anthropic.types.MessageParam ]
        messages_pre: list[ AnthropicMessage ] = [ ]
        for canister in canisters:
            if _decide_exclude_message( model, canister ): continue
            message = _nativize_message(
                model, canister, supplements )
            messages_pre.append( message )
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
        # TODO: Caching.
        # TODO? Client-side rate-limiting.
        client = model.client.produce_implement( )
        messages, extra_count = _sanitize_messages_for_tokenization(
            dict( messages = [ { 'role': 'user', 'content': text } ] ) )
        try:
            response = await client.beta.messages.count_tokens(
                messages = messages, model = model.name )
        except Exception as exc:
            # TODO? Use client-side fallback counting method.
            raise __.ModelOperateFailure(
                model = model,
                operation = 'count text tokens',
                cause = exc ) from exc
        return response.input_tokens - extra_count

    async def count_conversation_tokens_v0(
        self, model: Model, messages: __.MessagesCanisters, supplements
    ) -> int:
        # TODO: Caching.
        # TODO? Client-side rate-limiting.
        args = _prepare_client_arguments(
            service = self,
            model = model,
            messages = messages,
            supplements = supplements,
            controls = { } )
        args.pop( 'max_tokens', None )
        args.pop( 'stream', None )
        messages_, extra_count = _sanitize_messages_for_tokenization( args )
        args[ 'messages' ] = messages_
        client = model.client.produce_implement( )
        try: response = await client.beta.messages.count_tokens( **args )
        except Exception as exc:
            # TODO? Use client-side fallback counting method.
            raise __.ModelOperateFailure(
                model = model,
                operation = 'count conversation tokens',
                cause = exc ) from exc
        return response.input_tokens - extra_count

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
        should_stream = (
                model.attributes.supports_continuous_response
            and args.get( 'stream', True ) )
        if should_stream:
            return await _converse_continuous_v0( model, args, reactors )
        return await _converse_complete_v0( model, args, reactors )


def _control_names( model: Model ) -> frozenset[ str ]:
    ''' Names of controls available to model. '''
    names: set[ str ] = set( )
    for control in model.attributes.controls:
        if isinstance( control, __.cabc.Mapping ):
            if name := control.get( 'name' ): names.add( name )
            continue
        names.add( control.name )
    return frozenset( names )


def _sanitize_messages_for_tokenization(
    arguments: __.cabc.Mapping[ str, __.typx.Any ]
) -> tuple[ list[ AnthropicMessage ], int ]:
    messages = list( arguments[ 'messages' ] )
    # [anthropic.BadRequestError] Error code: 400
    # all messages must have non-empty content except for the optional
    # final assistant message
    # [anthropic.BadRequestError] Error code: 400
    # text content blocks must contain non-whitespace text
    extra_message = { 'role': 'user', 'content': 'I' }
    extra_count = 0
    if not messages:
        # [anthropic.BadRequestError] Error code: 400
        # at least one message is required
        extra_count += 1
        return [ extra_message ], extra_count
    message = messages[ -1 ]
    # [anthropic.BadRequestError] Error code: 400
    # When using tools, pre-filling the `assistant` response is
    # not supported.
    if 'tools' in arguments and 'assistant' == message[ 'role' ]:
        messages.append( extra_message )
        extra_count += 1
    return messages, extra_count


def _append_user_cache_control_watermarks(
    messages: list[ AnthropicMessage ]
) -> list[ AnthropicMessage ]:
    ''' Adds cache control to last two user messages in conversation. '''
    # Note: Caching of user messages is not worth it in sporadic
    #       conversational contexts. Only worthwhile when messages are
    #       being continuously shared by multiple conversational contexts
    #       or conversation frequency is higher than once per 5 minutes.
    #       We could consider a heuristic with tool use detection, since that
    #       typically indicates higher frequency.
    return messages
#    for i, message in enumerate( reversed( messages ) ):
#        if 1 < i: break
#        if 'user' != message[ 'role' ]: continue
#        content = message[ 'content' ]
#        if isinstance( content, str ):
#            content = [ { 'text': content, 'type': 'text' } ]
#            message[ 'content' ] = content
#        for block in reversed( content ):
#            if block[ 'type' ] not in ( 'text', 'base64' ): continue
#            block[ 'cache_control' ] = { 'type': 'ephemeral' }
#            break
#    return messages


def _canister_from_response_element( model, element ):
    # TODO: Appropriate error classes.
    attributes = __.types.SimpleNamespace(
        behaviors = [ ],
        model_context = {
            'provider': model.provider.name,
            'client': model.client.name,
            'model': model.name,
        },
    )
    match element.type:
        case 'text':
            content = element.text
            # TODO: Lookup MIME type from model response format preferences.
            mimetype = 'text/markdown'
            return (
                __.MessageRole.Assistant
                .produce_canister( attributes = attributes )
                .add_content( content, mimetype = mimetype ) )
        case 'tool_use':
            attributes.invocation_data = [ ]
            return (
                __.MessageRole.Invocation
                .produce_canister( attributes = attributes ) )
    raise __.MessageRoleInvalidity(
        element.type, "element conversion" )


def _collect_response_as_content_v0( model, indices, event, reactors ):
    index = event.index
    if not ( content := event.delta.text ): return
    indices.canisters[ index ][ 0 ].data += content
    if index: return # TODO: Support response arrays.
    reactors.updater( indices.references[ index ] )


def _collect_supervisor_instructions(
    model: Model, canisters: __.MessagesCanisters
) -> dict[ str, __.typx.Any ]:
    instructions = [ ]
    for canister in canisters:
        if __.MessageRole.Supervisor is not canister.role: continue
        instructions.append( canister[ 0 ].data )
    if not instructions: return { }
    return dict( system = [ {
        'type': 'text',
        'text': '\n\n'.join( instructions ),
        # Note: Caching of supervisor instructions is not worth it in sporadic
        #       conversational contexts. Only worthwhile when instructions are
        #       being continuously shared by multiple conversational contexts.
        #'cache_control': { 'type': 'ephemeral' },
    } ] )


async def _converse_complete_v0(
    model: Model, arguments: dict[ str, __.typx.Any ], reactors
): # TODO: return signature
    error = __.funct.partial(
        __.ModelOperateFailure, model = model, operation = 'chat completion' )
    client = model.client.produce_implement( )
    from anthropic import AnthropicError
    try: response = await client.messages.create( **arguments )
    except AnthropicError as exc: raise error( cause = exc ) from exc
    return _process_complete_response_v0( model, response, reactors )


async def _converse_continuous_v0(
    model: Model, arguments: dict[ str, __.typx.Any ], reactors
): # TODO: return signature
    error = __.funct.partial(
        __.ModelOperateFailure, model = model, operation = 'chat completion' )
    client = model.client.produce_implement( )
    from anthropic import AnthropicError
    try:
        async with client.messages.stream( **arguments ) as response:
            return await _process_continuous_response_v0(
                model, response, reactors )
    except AnthropicError as exc: raise error( cause = exc ) from exc


def _decide_exclude_message(
    model: Model, canister: __.MessageCanister
) -> bool:
    match canister.role:
        case __.MessageRole.Supervisor:
            # We collect system instructions separately,
            # since there is not an Anthropic message type for them.
            return True
    return False


def _finalize_response_event_capture_v0( model, indices, event, reactors ):
    index = event.index
    match event.content_block.type:
        case 'text': return # Already accumulated.
        case 'tool_use':
            indices.records[ index ] = dict( tool_use = event.content_block )


def _initialize_response_event_capture_v0( model, indices, event, reactors ):
    index = event.index
    if index in indices.canisters: return
    match event.content_block.type:
        case 'text': pass
        case 'tool_use':
            if indices.canisters: return # subordinate to text
    indices.canisters[ index ] = canister = (
        _canister_from_response_element( model, event.content_block ) )
    indices.references[ index ] = reactors.allocator( canister )


def _merge_native_message(
    model: Model,
    anchor: AnthropicMessage,
    cursor: AnthropicMessage,
    indicate_elision: bool = False,
):
    ''' Merges cursor message into anchor message. '''
    if not isinstance( anchor[ 'content' ], list ):
        anchor[ 'content' ] = (
            [ { 'text': anchor[ 'content' ], 'type': 'text' } ] )
    if not isinstance( cursor[ 'content' ], list ):
        cursor[ 'content' ] = (
            [ { 'text': cursor[ 'content' ], 'type': 'text' } ] )
    anchor[ 'content' ].extend( cursor[ 'content' ] )


def _nativize_assistant_message(
    model: Model, canister: __.MessageCanister, supplements
) -> AnthropicMessage:
    context = { 'role': 'assistant' }
    content = _nativize_message_content( model, canister )
    if hasattr( canister.attributes, 'invocation_data' ):
        context = _nativize_invocation_message( model, canister, supplements )
        if ( extra_content := context.pop( 'content', None ) ):
            if isinstance( content, str ):
                content = [ { 'text': content, 'type': 'text' } ]
            content.extend( extra_content )
    return dict( content = content, **context )


def _nativize_document_message(
    model: Model, canister: __.MessageCanister
) -> AnthropicMessage:
    context = { 'role': 'user' }
    content = '\n\n'.join( (
        '## Supplemental Information ##', canister[ 0 ].data ) )
    return dict( content = content, **context )


def _nativize_invocation_message(
    model: Model, canister: __.MessageCanister, supplements
) -> AnthropicMessage:
    attributes = canister.attributes
    content: AnthropicMessageContent
    context = { 'role': 'assistant' }
    model_context = getattr( attributes, 'model_context', { } ).copy( )
    supplement = model_context.get( 'supplement', { } )
    # When no invocables are supplied, but previous invocations were
    # made, then we need to appease the following quirk:
    #     [anthropic.BadRequestError] Error code: 400 -
    #     Requests which include `tool_use` or `tool_result` blocks must
    #     define tools.
    supports_invocations = (
            model.attributes.supports_invocations
        and model.provider.name == model_context.get( 'provider' )
        and 'invokers' in supplements
        and 'tool_use' in supplement )
    if not supports_invocations:
        # TODO? Customizable elision text.
        text = '(Note: Functions invocation elided from conversation.)'
        content = [ { 'text': text, 'type': 'text' } ]
    # Per invocation-data-contract: round-trip the provider supplement as
    # opaque payload onto the wire message. The tool_use blocks carry
    # provider-issued identifiers (id, name, input) that the same-provider
    # replay path depends on; the application never inspects them.
    else: content = supplement[ 'tool_use' ]
    return dict( content = content, **context )


def _nativize_message(
    model: Model, canister: __.MessageCanister, supplements
) -> AnthropicMessage:
    role = canister.role
    match role:
        case __.MessageRole.Assistant:
            return _nativize_assistant_message( model, canister, supplements )
        case __.MessageRole.Document:
            return _nativize_document_message( model, canister )
        case __.MessageRole.Invocation:
            return _nativize_invocation_message( model, canister, supplements )
        case __.MessageRole.Result:
            return _nativize_result_message( model, canister, supplements )
        case __.MessageRole.User:
            return _nativize_user_message( model, canister )
    raise __.ProviderIncompatibilityError(
        provider = model.provider, entity_name = f"role {role.value!r}" )


def _nativize_message_content(
    model: Model, canister: __.MessageCanister
) -> AnthropicMessageContent:
    # TODO: Handle audio and image contents.
    match len( canister ):
        case 0: return ''
        case 1: return canister[ 0 ].data
        case _:
            # Build multipart message.
            return [
                { 'text': getattr( content, 'data' ), 'type': 'text' }
                for content in canister ]


def _nativize_result_message(
    model: Model, canister: __.MessageCanister, supplements
) -> AnthropicMessage:
    attributes = canister.attributes
    content: AnthropicMessageContent
    context = { 'role': 'user' }
    model_context = getattr( attributes, 'model_context', { } ).copy( )
    # When no invocables are supplied, but previous invocations were
    # made, then we need to appease the following quirk:
    #     [anthropic.BadRequestError] Error code: 400 -
    #     Requests which include `tool_use` or `tool_result` blocks must
    #     define tools.
    supports_invocations = (
            model.attributes.supports_invocations
        and model.provider.name == model_context.get( 'provider' )
        and 'invokers' in supplements )
    # Per invocation-data-contract: the supplement on the canister is the
    # provider-originated result envelope. Spread into the wire block
    # without mutating the canister attribute (the spread creates a new
    # content-block dict; the supplement on attributes stays unchanged).
    supplement = model_context[ 'supplement' ]
    if not supports_invocations:
        content = '\n\n'.join( (
            '## Functions Invocation Result ##', canister[ 0 ].data ) )
        content = [ { 'text': content, 'type': 'text' } ]
    else:
        content = [ {
            'content': _nativize_message_content( model, canister ),
            **supplement } ]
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
) -> AnthropicMessage:
    content: AnthropicMessageContent
    context = { 'role': 'user' }
    content = _nativize_message_content( model, canister )
    return dict( content = content, **context )


def _perform_response_event_capture_v0( model, indices, event, reactors ):
    match event.delta.type:
        case 'input_json_delta': return # Accumulate via SDK.
        case 'text_delta':
            _collect_response_as_content_v0( model, indices, event, reactors )


def _postprocess_response_canisters( model, indices, reactors ):
    # TODO? Deduplicate tool use from multiple responses.
    invocation_data = supplement = None
    if indices.records:
        invocation_data = _reconstitute_invocations( indices.records )
        tool_uses = [
            record[ 'tool_use' ].to_dict( )
            for record in indices.records.values( )
            if 'tool_use' in record ]
        # TODO? Record other Anthropic-specific parts of response.
        supplement = dict( tool_use = tool_uses )
    # TODO: Callbacks support for response arrays.
    for index, canister in indices.canisters.items( ):
        if index: continue
        if invocation_data and supplement:
            canister.attributes.invocation_data = invocation_data
            canister.attributes.model_context[ 'supplement' ] = supplement
            reactors.updater( indices.references[ index ] )


def _prepare_client_arguments(
    service: Conversers,
    model: Model,
    messages: __.MessagesCanisters,
    supplements,
    controls: __.ControlsInstancesByName,
) -> dict[ str, __.typx.Any ]:
    controls_native = service.nativize_controls( model, controls )
    supervisor_instructions = (
        _collect_supervisor_instructions( model, messages ) )
    supplements_native = _nativize_supplements_v0(
        service, model, supplements )
    messages_native = service.nativize_messages_v0(
        model, messages, supplements )
    return dict(
        messages = messages_native,
        **supervisor_instructions, **supplements_native, **controls_native )


def _process_complete_response_v0( model, response, reactors ):
    indices = __.create_response_indices( )
    indices.canisters.update( {
        i: _canister_from_response_element( model, element )
        for i, element in enumerate( response.content ) } )
    indices.records.update( {
        i: dict( tool_use = element )
        for i, element in enumerate( response.content )
        if 'tool_use' == element.type } )
    # TODO: Callbacks support for response arrays.
    indices.references.update( {
        index: reactors.allocator( canister ) for index, canister
        in indices.canisters.items( ) if not index } )
    _postprocess_response_canisters( model, indices, reactors )
    return indices.references[ 0 ]


async def _process_continuous_response_v0( model, response, reactors ):
    indices = __.create_response_indices( )
    async for event in response:
        #ic( event )
        try:
            _process_response_event_v0( model, indices, event, reactors )
        except Exception:
            for reference in indices.references.values( ):
                reactors.deallocator( reference )
            raise
    _postprocess_response_canisters( model, indices, reactors )
    # TODO: Callbacks support for response arrays.
    return indices.references[ 0 ]


def _process_response_event_v0( model, indices, event, reactors ):
    match event.type:
        case 'content_block_delta':
            _perform_response_event_capture_v0(
                model, indices, event, reactors )
        case 'content_block_start':
            _initialize_response_event_capture_v0(
                model, indices, event, reactors )
        case 'content_block_stop':
            _finalize_response_event_capture_v0(
                model, indices, event, reactors )
        case 'input_json': pass # Content block delta has index field.
        case 'message_delta': pass # Content block delta has index field.
        case 'message_start': pass # Content block delta has index field.
        case 'message_stop': pass # TODO? Inspect 'stop_reason' and 'usage'.
        case 'text': pass # Content block delta has index field.


def _reconstitute_invocations( records ):
    ''' Produces normalized invocation records from wire-shape tool uses.

        Per invocation-data-contract: writes durable descriptors with
        ``name``, ``arguments``, harness-minted ``correlation_id``, and
        ``processor`` for application consumption. Provider envelope data
        (id, type) travels only in ``model_context.supplement`` for
        same-provider replay and is never used as ``correlation_id``. '''
    invocations = [ ]
    for record in records.values( ):
        if 'tool_use' not in record: continue
        tool_use = record[ 'tool_use' ]
        name = tool_use.name
        arguments = dict( tool_use.input )
        invocations.append( dict(
            name = name,
            arguments = arguments,
            correlation_id = __.produce_invocation_correlation_id( ),
            processor = __.InvocationProcessor.Application.value,
        ) )
    return invocations


def _refine_native_message(
    model: Model,
    anchor: AnthropicMessage,
    cursor: AnthropicMessage,
) -> NativeMessageRefinementActions:
    ''' Determines how to handle cursor message relative to anchor. '''
    anchor_role = anchor[ 'role' ]
    cursor_role = cursor[ 'role' ]
    if 'user' == anchor_role == cursor_role:
        # Check if both messages contain tool results.
        anchor_has_tool = any(
            isinstance( block, dict ) and 'type' in block
            and 'tool_result' == block[ 'type' ]
            for block in anchor[ 'content' ]
            if isinstance( anchor[ 'content' ], list ) )
        cursor_has_tool = any(
            isinstance( block, dict ) and 'type' in block
            and 'tool_result' == block[ 'type' ]
            for block in cursor[ 'content' ]
            if isinstance( cursor[ 'content' ], list ) )
        if anchor_has_tool and cursor_has_tool:
            _merge_native_message( model, anchor, cursor )
            return NativeMessageRefinementActions.Merge
    return NativeMessageRefinementActions.Retain


def _filter_unmatched_tool_uses(
    messages: list[ AnthropicMessage ]
) -> list[ AnthropicMessage ]:
    ''' Filters out tool use blocks that have no matching result. '''
    tool_result_ids = set( )
    filtered_messages: list[ AnthropicMessage ] = [ ]
    for message in reversed( messages ):
        content = message[ 'content' ]
        if not isinstance( content, list ):
            filtered_messages.append( message )
            continue
        filtered_blocks = [ ]
        for block in content:
            if not isinstance( block, dict ):
                filtered_blocks.append( block )
                continue
            match block.get( 'type' ):
                case 'tool_result':
                    if 'tool_use_id' in block:
                        tool_result_ids.add( block[ 'tool_use_id' ] )
                    filtered_blocks.append( block )
                case 'tool_use':
                    if block.get( 'id' ) in tool_result_ids:
                        filtered_blocks.append( block )
                case _:
                    filtered_blocks.append( block )
        if filtered_blocks:
            message_filtered = dict( message )
            message_filtered[ 'content' ] = filtered_blocks
            filtered_messages.append( message_filtered )
    return list( reversed( filtered_messages ) )


def _refine_native_messages(
    model: Model,
    messages_pre: list[ AnthropicMessage ],
) -> list[ AnthropicMessage ]:
    ''' Refines sequence of native messages. '''
    anchor = None
    messages: list[ AnthropicMessage ] = [ ]
    messages_pre = _filter_unmatched_tool_uses( messages_pre )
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
    return _append_user_cache_control_watermarks( messages )
