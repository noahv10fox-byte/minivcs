def three_way_merge(base, ours, theirs):
    base_lines = base.splitlines()
    ours_lines = ours.splitlines()
    theirs_lines = theirs.splitlines()
    if len(base_lines) == len(ours_lines) == len(theirs_lines):
        out = []
        for i in range(len(base_lines)):
            b, o, t = base_lines[i], ours_lines[i], theirs_lines[i]
            if o == t:
                out.append(o)
            elif o == b:
                out.append(t)
            elif t == b:
                out.append(o)
            else:
                out.append("<<<<<<< ours")
                out.append(o)
                out.append("=======")
                out.append(t)
                out.append(">>>>>>> theirs")
        return "\n".join(out) + ("\n" if out else "")
    if ours == base:
        return theirs if theirs.endswith("\n") else theirs + "\n"
    if theirs == base:
        return ours if ours.endswith("\n") else ours + "\n"
    return ("<<<<<<< ours\n" + ours + "\n=======\n" + theirs +
            "\n>>>>>>> theirs\n")