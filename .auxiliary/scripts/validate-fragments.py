#!/usr/bin/env python3
''' Validates Towncrier fragment names and reStructuredText. '''

import io as _io
import re as _re
import sys as _sys
import tomllib as _tomllib
from pathlib import Path as _Path

from docutils.core import publish_doctree as _publish_doctree


# Reject implicit roles while allowing explicit roles and inline literals.
_DEFAULT_ROLE_PATTERN = _re.compile( r'(?<!:)`(?!`)([^`]+)`(?!`)' )


def validate_fragment( path: _Path, name_pattern: _re.Pattern[ str ] ) -> str:
    ''' Returns a diagnostic for an invalid fragment, or an empty string. '''
    if not name_pattern.fullmatch( path.name ):
        return f'{path}: expected +<name>.<type>.rst or <issue>.<type>.rst.'
    content = path.read_text( encoding = 'utf-8' )
    if _DEFAULT_ROLE_PATTERN.search( content ):
        return f'{path}: use double backticks or an explicit role.'
    warnings_stream = _io.StringIO( )
    _publish_doctree( content, settings_overrides = {
        '_disable_config': True,
        'file_insertion_enabled': False,
        'raw_enabled': False,
        'report_level': 2,
        'halt_level': 5,
        'warning_stream': warnings_stream,
    } )
    warnings = warnings_stream.getvalue( ).rstrip( )
    return f'{path}: reST warnings:\n{warnings}' if warnings else ''


def main( ) -> int:
    ''' Checks the project's Towncrier fragment directory. '''
    with _Path( 'pyproject.toml' ).open( 'rb' ) as file:
        towncrier = _tomllib.load( file )[ 'tool' ][ 'towncrier' ]
    fragments = sorted( _Path( towncrier[ 'directory' ] ).glob( '*.rst' ) )
    if not fragments:
        print( 'No Towncrier fragments to validate.' )
        return 0
    types = '|'.join(
        _re.escape( type_[ 'directory' ] ) for type_ in towncrier[ 'type' ] )
    pattern = _re.compile( rf'(?:\+[\w][\w.-]*|\d+)\.(?:{types})\.rst' )
    failed = False
    for fragment in fragments:
        diagnostic = validate_fragment( fragment, pattern )
        if diagnostic:
            print( diagnostic, file = _sys.stderr )
            failed = True
        else: print( f'{fragment} OK' )
    return int( failed )


if __name__ == '__main__':
    _sys.exit( main( ) )
