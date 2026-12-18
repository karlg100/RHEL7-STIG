"""Plan the EL7 difok policy without changing unrelated pwquality options."""
import re

from ansible.errors import AnsibleFilterError


SETTING = re.compile(r"(?i)^[ \t]*difok(?=[ \t=]|$)[^#\r\n]*(?P<comment>#[^\r\n]*)?$")
VALUE = re.compile(r"(?i)^[ \t]*difok[ \t]*(?:=[ \t]*)?([+-]?[0-9]+)[ \t]*(?:#.*)?$")
PAM = re.compile(r"^([ \t]*-?password[ \t]+(?:\[[^]\n]+\]|\S+)[ \t]+(?:\S*/)?pam_pwquality\.so)(?=[ \t]|$)(.*)$")
ARG = re.compile(r"(?i)(?<!\S)difok=([^ \t]+)")


def integer(value):
    # libpwquality accepts signed decimal integers, but rejects INT_MIN/MAX.
    if isinstance(value, bool) or not re.match(r"^[+-]?[0-9]+$", str(value).strip()):
        raise AnsibleFilterError("difok must be an integer or a signed decimal integer string")
    number = int(value)
    if not -2147483648 < number < 2147483647:
        raise AnsibleFilterError("difok is outside the EL7 libpwquality integer range")
    return number


def valid_existing(value):
    try:
        return integer(value)
    except AnsibleFilterError:
        return 0


def pam_records(text):
    # Keep physical line continuations intact while examining logical records.
    records = []
    pending = ""
    for line in text.splitlines(True):
        pending += line
        if not line.rstrip("\r\n").endswith("\\"):
            records.append(pending)
            pending = ""
    if pending:
        records.append(pending)
    return records


def policy(main, pam_files, requested=8):
    requested = integer(requested)
    existing = []
    for line in main.splitlines():
        match = VALUE.match(line)
        if match:
            existing.append(valid_existing(match.group(1)))
    for text in pam_files.values():
        for record in pam_records(text):
            logical = record.replace("\\\n", " ").rstrip("\r\n")
            active = logical.split("#", 1)[0]
            match = PAM.match(active)
            if match:
                existing.extend(valid_existing(m.group(1)) for m in ARG.finditer(match.group(2)))
    target = max([8] + existing) if requested == 8 else requested
    output = []
    written = False
    for line in main.splitlines(True):
        match = SETTING.match(line.rstrip("\r\n"))
        if not match:
            output.append(line)
            continue
        comment = match.group("comment") or ""
        if not written:
            output.append("difok = {}{}\n".format(target, " " + comment if comment else ""))
            written = True
        elif comment:
            output.append(comment + "\n")
    if not written:
        if output and not output[-1].endswith("\n"):
            output[-1] += "\n"
        output.append("difok = {}\n".format(target))
    pam_output = {}
    for path, text in pam_files.items():
        records = []
        for record in pam_records(text):
            logical = record.replace("\\\n", " ").rstrip("\r\n")
            active, separator, comment = logical.partition("#")
            match = PAM.match(active)
            if match and ARG.search(match.group(2)):
                # The main file now owns difok. Preserve every unrelated token.
                args = ARG.sub("", match.group(2)).rstrip()
                records.append(match.group(1) + args + (" " if separator else "") + separator + comment + ("\n" if record.endswith("\n") else ""))
            else:
                records.append(record)
        pam_output[path] = "".join(records)
    return {"difok": target, "main": "".join(output), "pam": pam_output}


def difok_arguments(text):
    # Match the same last line selected by RHEL-07-010119's lineinfile task.
    matches = [line for line in text.splitlines()
               if re.match(r"^#?password\s+(required|requisite) pam_pwquality.so retry", line)]
    if not matches or matches[-1].startswith("#"):
        return ""
    args = ARG.findall(matches[-1].split("#", 1)[0])
    return "".join(" difok=" + value for value in args)


class FilterModule:
    def filters(self):
        return {"rhel7stig_difok_policy": policy, "rhel7stig_difok_arguments": difok_arguments}
