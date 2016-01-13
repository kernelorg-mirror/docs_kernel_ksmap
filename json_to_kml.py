#!/usr/bin/env python
#
# converted a bunch of json files into a kml file
# -bigeasy

import sys
import glob
import json
import argparse
import codecs
from fcntl import lockf, LOCK_EX

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-f', dest='filepattern', action='store', required=True)
    parser.add_argument('-d', dest='dryrun', action='store_true')
    parser.add_argument('-s', dest='skipinvalid', action='store_true')
    args = parser.parse_args()

    kml_file = "<kml><Document><Folder>\n"

    # Lock before scanning the directory, unlock on exit
    lockh = open("/tmp/json_to_kml.lock", 'w')
    lockf(lockh, LOCK_EX)

    for filename in glob.glob(args.filepattern):
        with open(filename) as data_file:    
            try:
                data = json.load(data_file)
            except ValueError as e:
                print "In file " + filename + ":"
                print e
                if args.skipinvalid:
                    continue
                sys.exit(1)

            # check for members
            try:
                if "![CDATA" in data["name"]:
                    raise ValueError('CDATA no allowed')
                if "![CDATA" in data["description"]:
                    raise ValueError('CDATA no allowed')
                if "![CDATA" in data["location"]["latitude"]:
                    raise ValueError('CDATA no allowed')
                if "![CDATA" in data["location"]["longitude"]:
                    raise ValueError('CDATA no allowed')
            except:
                print "File " + filename + " is not correct"
                if args.skipinvalid:
                    continue
                sys.exit(1)

            kml_file += "<Placemark><name>" + data["name"] + \
                "</name><Point><coordinates>" +  data["location"]["longitude"] + "," + data["location"]["latitude"] + \
                "</coordinates></Point><description>" + data["description"] + \
                "</description></Placemark>\n"

    if args.dryrun:
        sys.exit(0)

    kml_file += "</Folder></Document></kml>\n"

    with codecs.open("developers.kml", "w", "utf-8") as tfile:
        tfile.write(kml_file)
    sys.exit(0)
