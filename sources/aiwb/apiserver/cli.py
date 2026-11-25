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


''' CLI for executing, inspecting, and testing API server. '''


from . import __
from . import server as _server


class ExecuteServerCommand( __.ApplicationCliExecuteServerCommand ):
    ''' Runs API server until signal. '''

    def __init__( self ) -> None: pass

    async def __call__(
        self,
        auxdata: __.ApplicationGlobals,
        display: __.CliConsoleDisplay,
    ):
        scribe = __.acquire_scribe( __package__ )
        await self.execute_until_signal(
            auxdata = auxdata, display = display, scribe = scribe )


ApiServerCliCommand: __.typx.TypeAlias = __.typx.Union[
    __.typx.Annotated[
        __.CoreCliInspectCommand,
        __.tyro.conf.subcommand( 'inspect', prefix_name = False ),
    ],
    __.typx.Annotated[
        ExecuteServerCommand,
        __.tyro.conf.subcommand( 'execute', prefix_name = False ),
    ],
]


class CliBase( __.ApplicationCliBase ):
    ''' CLI for execution, inspection, and tests of API server. '''

    api: _server.Control = __.dcls.field( default_factory = _server.Control )

    def prepare_invocation_args(
        self,
    ) -> __.cabc.Mapping[ str, __.typx.Any ]:
        args: __.accret.Dictionary[ str, __.typx.Any ] = __.accret.Dictionary(
            __.ApplicationCliBase.prepare_invocation_args( self ) )
        args[ 'apiserver' ] = self.api
        return args


class Cli( CliBase ):
    ''' CLI for execution, inspection, and tests of API server. '''

    command: ApiServerCliCommand

    async def __call__( self ):
        ''' Invokes command after API server preparation. '''
        nomargs = self.prepare_invocation_args( )
        from .preparation import prepare
        async with __.ctxl.AsyncExitStack( ) as exits:
            auxdata = await prepare( exits = exits, **nomargs )
            await self.command( auxdata = auxdata, display = self.display )


def execute_cli( ):
    from asyncio import run
    config = (
        #__.tyro.conf.OmitSubcommandPrefixes,
        __.tyro.conf.EnumChoicesFromValues,
    )
    default = Cli(
        configuration = __.ApplicationCliConfigurationModifiers( ),
        display = __.CliConsoleDisplay( ),
        inscription = (
            __.CliInscriptionControl(
                mode = __.appcore.ScribePresentations.Rich ) ),
        command = ExecuteServerCommand( ),
    )
    run( __.tyro.cli( Cli, config = config, default = default )( ) )
