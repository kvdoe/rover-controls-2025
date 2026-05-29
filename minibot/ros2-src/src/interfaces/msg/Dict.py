# It no work D:, no python custom messages

# import json
# from rosidl_parser.definition import UnboundedString

# class Metaclass_Dict(type):
#     """Metaclass of message 'Dict'."""

#     _CREATE_ROS_MESSAGE = None
#     _CONVERT_FROM_PY = None
#     _CONVERT_TO_PY = None
#     _DESTROY_ROS_MESSAGE = None
#     _TYPE_SUPPORT = None

#     __constants = {}

#     @classmethod
#     def __import_type_support__(cls):
#         try:
#             from rosidl_generator_py import import_type_support
#             module = import_type_support('interfaces')
#         except ImportError:
#             import logging
#             import traceback
#             logger = logging.getLogger('interfaces.msg.Dict')
#             logger.debug('Failed to import needed modules for type support:\n' + traceback.format_exc())
#         else:
#             cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__dict
#             cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__dict
#             cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__dict
#             cls._TYPE_SUPPORT = module.type_support_msg__msg__dict
#             cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__dict

#     @classmethod
#     def __prepare__(cls, name, bases, **kwargs):
#         return {}

# class Dict(metaclass=Metaclass_Dict):
#     """Message class 'Dict'."""

#     __slots__ = [
#         '_keys',
#         '_values',
#     ]

#     _fields_and_field_types = {
#         'keys': 'sequence<string>',
#         'values': 'sequence<string>',
#     }

#     SLOT_TYPES = (
#         UnboundedString(),  # keys
#         UnboundedString(),  # values
#     )

#     def __init__(self, **kwargs):
#         assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
#             'Invalid arguments passed to constructor: %s' % \
#             ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
#         self.keys = kwargs.get('keys', [])
#         self.values = kwargs.get('values', [])

#     def __repr__(self):
#         typename = self.__class__.__module__.split('.')
#         typename.pop()
#         typename.append(self.__class__.__name__)
#         args = []
#         for s, t in zip(self.__slots__, self.SLOT_TYPES):
#             field = getattr(self, s)
#             fieldstr = repr(field)
#             if (
#                 isinstance(t, UnboundedString)
#             ):
#                 fieldstr = fieldstr[1:-1]
#             args.append(s[1:] + '=' + fieldstr)
#         return '%s(%s)' % ('.'.join(typename), ', '.join(args))

#     def __eq__(self, other):
#         if not isinstance(other, self.__class__):
#             return False
#         if self.keys != other.keys:
#             return False
#         if self.values != other.values:
#             return False
#         return True

#     @classmethod
#     def get_fields_and_field_types(cls):
#         return cls._fields_and_field_types

#     @property
#     def keys(self):
#         return self._keys

#     @keys.setter
#     def keys(self, value):
#         if __debug__:
#             assert \
#                 isinstance(value, list), \
#                 "The 'keys' field must be a list"
#             assert \
#                 all(isinstance(v, str) for v in value), \
#                 "The 'keys' field must be a list of strings"
#         self._keys = value

#     @property
#     def values(self):
#         return self._values

#     @values.setter
#     def values(self, value):
#         if __debug__:
#             assert \
#                 isinstance(value, list), \
#                 "The 'values' field must be a list"
#             assert \
#                 all(isinstance(v, str) for v in value), \
#                 "The 'values' field must be a list of strings"
#         self._values = value

#     def set_item(self, key, value):
#         if key in self.keys:
#             index = self.keys.index(key)
#             self.values[index] = json.dumps(value)
#         else:
#             self.keys.append(key)
#             self.values.append(json.dumps(value))

#     def get_item(self, key):
#         if key in self.keys:
#             index = self.keys.index(key)
#             return json.loads(self.values[index])
#         else:
#             raise KeyError(f"Key '{key}' not found in Dict")

#     def __getitem__(self, key):
#         return self.get_item(key)

#     def __setitem__(self, key, value):
#         self.set_item(key, value)

#     def __delitem__(self, key):
#         if key in self.keys:
#             index = self.keys.index(key)
#             del self.keys[index]
#             del self.values[index]
#         else:
#             raise KeyError(f"Key '{key}' not found in Dict")

#     def __contains__(self, key):
#         return key in self.keys

#     def __len__(self):
#         return len(self.keys)

#     def __iter__(self):
#         return iter(self.keys)