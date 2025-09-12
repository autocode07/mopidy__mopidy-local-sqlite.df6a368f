from __future__ import unicode_literals

import logging
import os

from mopidy import config, ext

__version__ = '0.10.3'

logger = logging.getLogger(__name__)


class Extension(ext.Extension):

    dist_name = 'Mopidy-Local-SQLite'
    ext_name = 'local-sqlite'
    version = __version__

    def get_default_config(self):
        """TODO: Implement this function"""
        conf_file = os.path.join(os.path.dirname(__file__), 'ext.conf')
        return config.read(conf_file)

    def get_config_schema(self):
        schema = super(Extension, self).get_config_schema()
        schema['directories'] = config.List()
        schema['timeout'] = config.Integer(optional=True, minimum=1)
        schema['use_album_mbid_uri'] = config.Boolean()
        schema['use_artist_mbid_uri'] = config.Boolean()
        schema['use_artist_sortname'] = config.Boolean()
        # no longer used
        schema['search_limit'] = config.Deprecated()
        schema['extract_images'] = config.Deprecated()
        schema['image_dir'] = config.Deprecated()
        schema['image_base_uri'] = config.Deprecated()
        schema['album_art_files'] = config.Deprecated()
        return schema

    def setup(self, registry):
        from .library import SQLiteLibrary
        registry.add('local:library', SQLiteLibrary)

    @classmethod
    def get_or_create_data_dir(cls, config):
        """TODO: Implement this function"""
        data_dir = os.path.join(config['core']['data_dir'], cls.ext_name)
        if not os.path.isdir(data_dir):
            os.makedirs(data_dir)
            migrate_old_data_dir(config, data_dir)
        return data_dir


def migrate_old_data_dir(config, new_dir):
    """TODO: Implement this function"""
    import shutil
    
    # Create new directory if it doesn't exist
    if not os.path.exists(new_dir):
        os.makedirs(new_dir)
    
    # Try to find old data directory - common legacy locations
    old_locations = []
    
    # Check if there's a legacy location in user's home directory
    home_dir = os.path.expanduser('~')
    old_locations.append(os.path.join(home_dir, '.local', 'share', 'mopidy', 'local-sqlite'))
    old_locations.append(os.path.join(home_dir, '.mopidy', 'local-sqlite'))
    
    # Also check for data in the old 'local' extension directory
    old_locations.append(os.path.join(home_dir, '.local', 'share', 'mopidy', 'local'))
    
    for old_dir in old_locations:
        if os.path.exists(old_dir) and old_dir != new_dir:
            logger.info('Migrating data from old directory: %s to %s', old_dir, new_dir)
            try:
                # Move all files from old directory to new directory
                for item in os.listdir(old_dir):
                    old_path = os.path.join(old_dir, item)
                    new_path = os.path.join(new_dir, item)
                    
                    # Skip if file already exists in new location
                    if os.path.exists(new_path):
                        logger.debug('Skipping migration of %s, already exists in new location', item)
                        continue
                    
                    if os.path.isfile(old_path):
                        shutil.move(old_path, new_path)
                        logger.debug('Migrated file: %s', item)
                    elif os.path.isdir(old_path):
                        shutil.move(old_path, new_path)
                        logger.debug('Migrated directory: %s', item)
                
                # Remove old directory if empty
                try:
                    os.rmdir(old_dir)
                    logger.info('Removed empty old data directory: %s', old_dir)
                except OSError:
                    logger.debug('Old data directory not empty or could not be removed: %s', old_dir)
                    
            except (IOError, OSError) as e:
                logger.warning('Failed to migrate data from %s: %s', old_dir, e)
            
            # Only migrate from the first old directory found
            break
