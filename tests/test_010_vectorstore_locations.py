# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-


''' Vector-store location templates. '''


from pathlib import Path
from types import SimpleNamespace

from sources.aiwb.vectorstores.core import derive_vectorstores_location


def test_001_expands_home_in_location_template( tmp_path: Path ) -> None:
    ''' Resolves the home placeholder before constructing the path. '''
    auxdata = SimpleNamespace(
        application = SimpleNamespace( name = 'aiwb' ),
        directories = SimpleNamespace( user_data_path = tmp_path ),
        provide_data_location = lambda: tmp_path )
    location = derive_vectorstores_location(
        auxdata, '{user_home}/stores/{application_name}' )
    assert location == Path.home( ) / 'stores' / 'aiwb' / 'vectorstores'
