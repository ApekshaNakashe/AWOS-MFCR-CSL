import os
import win32security
import ntsecuritycon as con

import subprocess
import os

# def unlock_file(path):
#     """
#     Equivalent to:
#         icacls file /remove:d Everyone
#         icacls file /inheritance:e
#     """

#     if not os.path.isfile(path):
#         return

#     print("UNLOCK:", path)

#     everyone_sid, _, _ = win32security.LookupAccountName("", "Everyone")

#     sd = win32security.GetFileSecurity(
#         path,
#         win32security.DACL_SECURITY_INFORMATION
#     )

#     old_dacl = sd.GetSecurityDescriptorDacl()

#     new_dacl = win32security.ACL()

#     if old_dacl:
#         for i in range(old_dacl.GetAceCount()):

#             ace = old_dacl.GetAce(i)

#             ace_type = ace[0][0]
#             access_mask = ace[1]
#             sid = ace[2]

#             # Skip Everyone Deny ACE
#             if ace_type == win32security.ACCESS_DENIED_ACE_TYPE and sid == everyone_sid:
#                 continue

#             if ace_type == win32security.ACCESS_ALLOWED_ACE_TYPE:
#                 new_dacl.AddAccessAllowedAceEx(
#                     win32security.ACL_REVISION_DS,
#                     0,
#                     access_mask,
#                     sid
#                 )

#             elif ace_type == win32security.ACCESS_DENIED_ACE_TYPE:
#                 # new_dacl.AddAccessDeniedAceEx(
#                 #     win32security.ACL_REVISION_DS,
#                 #     0,
#                 #     access_mask,
#                 #     sid
#                 # )
#                 deny_mask = (
#                     con.FILE_WRITE_DATA |
#                     con.FILE_APPEND_DATA |
#                     con.FILE_WRITE_ATTRIBUTES |
#                     con.FILE_WRITE_EA |
#                     con.DELETE |
#                     con.WRITE_DAC |
#                     con.WRITE_OWNER
#                 )

#                 new_dacl.AddAccessDeniedAceEx(
#                     win32security.ACL_REVISION_DS,
#                     0,
#                     con.FILE_GENERIC_READ,
#                     everyone_sid
#                 )

#     sd.SetSecurityDescriptorDacl(True, new_dacl, False)

#     win32security.SetFileSecurity(
#         path,
#         win32security.DACL_SECURITY_INFORMATION
#         | win32security.UNPROTECTED_DACL_SECURITY_INFORMATION,
#         sd
#     )

#     print("UNLOCKED")
# import win32security
# import ntsecuritycon as con

# def lock_file(path):
#     """
#     Equivalent to:
#         icacls file /inheritance:r
#         icacls file /deny Everyone:F
#     """

#     if not os.path.isfile(path):
#         return

#     print("LOCK:", path)

#     everyone_sid, _, _ = win32security.LookupAccountName("", "Everyone")

#     sd = win32security.GetFileSecurity(
#         path,
#         win32security.DACL_SECURITY_INFORMATION
#     )

#     old_dacl = sd.GetSecurityDescriptorDacl()

#     new_dacl = win32security.ACL()

#     # Preserve all existing ACEs
#     if old_dacl:
#         for i in range(old_dacl.GetAceCount()):
#             ace = old_dacl.GetAce(i)

#             ace_type = ace[0][0]
#             access_mask = ace[1]
#             sid = ace[2]

#             if ace_type == win32security.ACCESS_ALLOWED_ACE_TYPE:
#                 new_dacl.AddAccessAllowedAceEx(
#                     win32security.ACL_REVISION_DS,
#                     0,
#                     access_mask,
#                     sid
#                 )

#             elif ace_type == win32security.ACCESS_DENIED_ACE_TYPE:
#                 # new_dacl.AddAccessDeniedAceEx(
#                 #     win32security.ACL_REVISION_DS,
#                 #     0,
#                 #     access_mask,
#                 #     sid
#                 # )
#                 deny_mask = (
#                     con.FILE_WRITE_DATA |
#                     con.FILE_APPEND_DATA |
#                     con.FILE_WRITE_ATTRIBUTES |
#                     con.FILE_WRITE_EA |
#                     con.DELETE |
#                     con.WRITE_DAC |
#                     con.WRITE_OWNER
#                 )

#                 new_dacl.AddAccessDeniedAceEx(
#                     win32security.ACL_REVISION_DS,
#                     0,
#                     con.FILE_GENERIC_READ,
#                     everyone_sid
#                 )

#     # Add Everyone Deny Full Control
#     # new_dacl.AddAccessDeniedAceEx(
#     #     win32security.ACL_REVISION_DS,
#     #     0,
#     #     con.FILE_ALL_ACCESS,
#     #     everyone_sid
#     # )
#     deny_mask = (
#                 con.FILE_WRITE_DATA |
#                 con.FILE_APPEND_DATA |
#                 con.FILE_WRITE_ATTRIBUTES |
#                 con.FILE_WRITE_EA |
#                 con.DELETE |
#                 con.WRITE_DAC |
#                 con.WRITE_OWNER
#         )

#     new_dacl.AddAccessDeniedAceEx(
#                 win32security.ACL_REVISION_DS,
#                 0,
#                  con.FILE_GENERIC_READ,
#                 everyone_sid
#     )

#     sd.SetSecurityDescriptorDacl(True, new_dacl, False)

#     win32security.SetFileSecurity(
#         path,
#         win32security.DACL_SECURITY_INFORMATION
#         | win32security.PROTECTED_DACL_SECURITY_INFORMATION,
#         sd
#     )

#     print("LOCKED")

import os
import win32security
import ntsecuritycon as con

def unlock_file(path):
    
    if not os.path.isfile(path):
        return

    print("UNLOCK:", path)

    sd = win32security.GetFileSecurity(
        path,
        win32security.DACL_SECURITY_INFORMATION
    )

    win32security.SetFileSecurity(
        path,
        win32security.DACL_SECURITY_INFORMATION |
        win32security.UNPROTECTED_DACL_SECURITY_INFORMATION,
        sd
    )

    print("UNLOCKED")
def lock_file(path):
    if not os.path.isfile(path):
        return

    print("LOCK:", path)

    # Security descriptor
    sd = win32security.SECURITY_DESCRIPTOR()

    # SIDs
    system_sid, _, _ = win32security.LookupAccountName("", "SYSTEM")
    admin_sid, _, _ = win32security.LookupAccountName("", "Administrators")
    everyone_sid, _, _ = win32security.LookupAccountName("", "Everyone")

    # New ACL
    dacl = win32security.ACL()

    # SYSTEM - Full Control
    dacl.AddAccessAllowedAceEx(
        win32security.ACL_REVISION_DS,
        0,
        con.FILE_ALL_ACCESS,
        system_sid
    )

    # Administrators - Full Control
    dacl.AddAccessAllowedAceEx(
        win32security.ACL_REVISION_DS,
        0,
        con.FILE_ALL_ACCESS,
        admin_sid
    )

    # Everyone - Read Only
    dacl.AddAccessAllowedAceEx(
        win32security.ACL_REVISION_DS,
        0,
        con.FILE_GENERIC_READ |
        con.FILE_READ_ATTRIBUTES |
        con.FILE_READ_EA |
        con.SYNCHRONIZE,
        everyone_sid
    )

    sd.SetSecurityDescriptorDacl(True, dacl, False)

    win32security.SetFileSecurity(
        path,
        win32security.DACL_SECURITY_INFORMATION |
        win32security.PROTECTED_DACL_SECURITY_INFORMATION,
        sd
    )

    print("LOCKED")