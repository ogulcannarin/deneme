package product_test

import (
	"errors"
	"math"
	"testing"

	"product"
)

const exampleBody = "GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,"
const rmcBody = "GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W"

var exampleLine = "$" + exampleBody + "*47"

func xorSum(body string) string {
	var c byte
	for i := 0; i < len(body); i++ {
		c ^= body[i]
	}
	const hex = "0123456789ABCDEF"
	return string([]byte{hex[c>>4], hex[c&15]})
}

func fixLine(body string) string { return "$" + body + "*" + xorSum(body) }

func near(a, b float64) bool { return math.Abs(a-b) < 1e-6 }

func parseOK(t *testing.T, l string) product.Sentence {
	t.Helper()
	s, err := product.Parse(l)
	if err != nil {
		t.Fatalf("Parse(%q) returned error %v", l, err)
	}
	return s
}

func positionOf(t *testing.T, body string) (product.Fix, error) {
	t.Helper()
	return product.Position(parseOK(t, fixLine(body)))
}

func wantErr(t *testing.T, got, want error) {
	t.Helper()
	if !errors.Is(got, want) {
		t.Errorf("error = %v, want %v", got, want)
	}
}

func wantFix(t *testing.T, f product.Fix, sec int, lat, lon float64) {
	t.Helper()
	if f.Seconds != sec || !near(f.Lat, lat) || !near(f.Lon, lon) {
		t.Errorf("fix = %+v, want Seconds %d, Lat %v, Lon %v", f, sec, lat, lon)
	}
}

func TestChecksum(t *testing.T) {
	t.Run("Checksum of the example body GPGGA sentence is 47", func(t *testing.T) {
		if got := product.Checksum(exampleBody); got != "47" {
			t.Errorf("Checksum = %q, want 47", got)
		}
	})
	t.Run("Checksum is always two upper-case hex digits with zero padding", func(t *testing.T) {
		cases := []struct{ in, want string }{{"\x01", "01"}, {"\x0f", "0F"}, {"\xab", "AB"}, {"A", "41"}}
		for _, c := range cases {
			if got := product.Checksum(c.in); got != c.want {
				t.Errorf("Checksum(%q) = %q, want %q", c.in, got, c.want)
			}
		}
	})
	t.Run("Checksum of an empty body is 00", func(t *testing.T) {
		if got := product.Checksum(""); got != "00" {
			t.Errorf("Checksum of empty body = %q, want 00", got)
		}
	})
}

func TestParse(t *testing.T) {
	t.Run("The example line gives talker GP, type GGA and 14 fields with empty last two fields", func(t *testing.T) {
		s := parseOK(t, exampleLine)
		if s.Talker != "GP" || s.Type != "GGA" {
			t.Errorf("Talker %q Type %q, want GP GGA", s.Talker, s.Type)
		}
		if len(s.Fields) != 14 {
			t.Fatalf("len(Fields) = %d, want 14", len(s.Fields))
		}
		if s.Fields[0] != "123519" || s.Fields[11] != "M" || s.Fields[12] != "" || s.Fields[13] != "" {
			t.Errorf("Fields = %q", s.Fields)
		}
	})
	t.Run("A trailing CRLF or LF after the line is accepted and gives the same sentence", func(t *testing.T) {
		for _, l := range []string{exampleLine + "\r\n", exampleLine + "\n"} {
			s, err := product.Parse(l)
			if err != nil {
				t.Errorf("Parse(%q) error %v", l, err)
				continue
			}
			if s.Talker != "GP" || s.Type != "GGA" || len(s.Fields) != 14 {
				t.Errorf("Parse(%q) = %+v", l, s)
			}
		}
	})
	t.Run("Checksum digits in lower case are accepted as well as upper case", func(t *testing.T) {
		pre := "GPGGA,X"
		var c byte
		for i := 0; i < len(pre); i++ {
			c ^= pre[i]
		}
		body := pre + string([]byte{c ^ 0xAB})
		for _, cs := range []string{"ab", "AB"} {
			if _, err := product.Parse("$" + body + "*" + cs); err != nil {
				t.Errorf("Parse with checksum %s returned error %v", cs, err)
			}
		}
	})
	t.Run("A wrong checksum gives ErrChecksum", func(t *testing.T) {
		_, err := product.Parse("$" + exampleBody + "*48")
		wantErr(t, err, product.ErrChecksum)
	})
	t.Run("A line without a leading dollar sign gives ErrFormat", func(t *testing.T) {
		_, err := product.Parse(exampleLine[1:])
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("A line without an asterisk gives ErrFormat", func(t *testing.T) {
		_, err := product.Parse("$" + exampleBody)
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("A checksum that is not exactly two hex digits gives ErrFormat", func(t *testing.T) {
		for _, l := range []string{"$" + exampleBody + "*4", "$" + exampleBody + "*0047", "$" + exampleBody + "*4G"} {
			_, err := product.Parse(l)
			wantErr(t, err, product.ErrFormat)
		}
	})
	t.Run("An address that is not exactly five upper-case letters or digits gives ErrFormat", func(t *testing.T) {
		for _, body := range []string{"GPGG,1", "GPGGAX,1", "gpgga,1", "GP-GG,1", ",1"} {
			_, err := product.Parse(fixLine(body))
			wantErr(t, err, product.ErrFormat)
		}
	})
	t.Run("An address of five letters or digits is split into a two-character talker and a three-character type", func(t *testing.T) {
		s := parseOK(t, fixLine("12345,x"))
		if s.Talker != "12" || s.Type != "345" {
			t.Errorf("Talker %q Type %q, want 12 345", s.Talker, s.Type)
		}
	})
	t.Run("A bad address together with a wrong checksum gives ErrFormat, not ErrChecksum", func(t *testing.T) {
		_, err := product.Parse("$gpgga,1*00")
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("Fields holds the parts after the address, with empty parts included", func(t *testing.T) {
		s := parseOK(t, fixLine("GPGGA,,a,,"))
		if len(s.Fields) != 4 || s.Fields[0] != "" || s.Fields[1] != "a" || s.Fields[2] != "" || s.Fields[3] != "" {
			t.Errorf("Fields = %q, want [ a  ]", s.Fields)
		}
	})
	t.Run("A body with no comma after the address gives an empty Fields list", func(t *testing.T) {
		s := parseOK(t, fixLine("GPGGA"))
		if s.Talker != "GP" || s.Type != "GGA" || len(s.Fields) != 0 {
			t.Errorf("Sentence = %+v", s)
		}
	})
}

func TestPosition(t *testing.T) {
	t.Run("A GGA example line gives Seconds 45319, latitude 48.1173 and longitude 11.516667", func(t *testing.T) {
		f, err := product.Position(parseOK(t, exampleLine))
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 45319, 48.1173, 11.516667)
	})
	t.Run("A GGA sentence in the southern and western hemispheres gives negative latitude and longitude", func(t *testing.T) {
		f, err := positionOf(t, "GPGGA,000000,3330.000,S,15030.000,W,1,08,0.9,10.0,M,0.0,M,,")
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 0, -33.5, -150.5)
	})
	t.Run("A time fraction is ignored and 235959.99 gives Seconds 86399", func(t *testing.T) {
		f, err := positionOf(t, "GPGGA,235959.99,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,")
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 86399, 48.1173, 11.516667)
	})
	t.Run("A GGA sentence with quality 0 gives ErrNoFix", func(t *testing.T) {
		_, err := positionOf(t, "GPGGA,123519,4807.038,N,01131.000,E,0,08,0.9,545.4,M,46.9,M,,")
		wantErr(t, err, product.ErrNoFix)
	})
	t.Run("A GGA sentence with quality 0 and an unreadable latitude gives ErrNoFix, because quality is checked first", func(t *testing.T) {
		_, err := positionOf(t, "GPGGA,123519,48x7.038,N,01131.000,E,0,08,0.9,545.4,M,46.9,M,,")
		wantErr(t, err, product.ErrNoFix)
	})
	t.Run("A GGA sentence with quality 1 or 2 gives a fix", func(t *testing.T) {
		for _, q := range []string{"1", "2"} {
			f, err := positionOf(t, "GPGGA,123519,4807.038,N,01131.000,E,"+q)
			if err != nil {
				t.Errorf("quality %s: error %v", q, err)
				continue
			}
			wantFix(t, f, 45319, 48.1173, 11.516667)
		}
	})
	t.Run("A GGA sentence with fewer than six fields gives ErrFormat", func(t *testing.T) {
		_, err := positionOf(t, "GPGGA,123519,4807.038,N,01131.000,E")
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("An unreadable time in a GGA sentence gives ErrFormat", func(t *testing.T) {
		for _, tm := range []string{"12A519", ""} {
			_, err := positionOf(t, "GPGGA,"+tm+",4807.038,N,01131.000,E,1")
			wantErr(t, err, product.ErrFormat)
		}
	})
	t.Run("A hemisphere letter other than N or S or E or W gives ErrFormat", func(t *testing.T) {
		_, err := positionOf(t, "GPGGA,123519,4807.038,X,01131.000,E,1")
		wantErr(t, err, product.ErrFormat)
		_, err = positionOf(t, "GPGGA,123519,4807.038,N,01131.000,Q,1")
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("A latitude not in ddmm.mmm form gives ErrFormat", func(t *testing.T) {
		for _, la := range []string{"807.038", "48x7.038", ""} {
			_, err := positionOf(t, "GPGGA,123519,"+la+",N,01131.000,E,1")
			wantErr(t, err, product.ErrFormat)
		}
	})
	t.Run("A longitude not in dddmm.mmm form gives ErrFormat", func(t *testing.T) {
		for _, lo := range []string{"1131.000", "0113x.000", ""} {
			_, err := positionOf(t, "GPGGA,123519,4807.038,N,"+lo+",E,1")
			wantErr(t, err, product.ErrFormat)
		}
	})
	t.Run("Latitude and longitude decimals of any count are converted to decimal degrees", func(t *testing.T) {
		f, err := positionOf(t, "GPGGA,123519,4807.03,N,01131.5,E,1")
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 45319, 48+7.03/60, 11+31.5/60)
	})
	t.Run("An RMC example line gives Seconds 45319, latitude 48.1173 and longitude 11.516667", func(t *testing.T) {
		f, err := positionOf(t, rmcBody)
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 45319, 48.1173, 11.516667)
	})
	t.Run("An RMC sentence with status V gives ErrNoFix", func(t *testing.T) {
		_, err := positionOf(t, "GPRMC,123519,V,4807.038,N,01131.000,E,,,230394,,")
		wantErr(t, err, product.ErrNoFix)
	})
	t.Run("An RMC sentence in the southern and western hemispheres gives negative latitude and longitude", func(t *testing.T) {
		f, err := positionOf(t, "GPRMC,000100.5,A,3330.000,S,15030.000,W,0.0,0.0,010100,,")
		if err != nil {
			t.Fatalf("Position error %v", err)
		}
		wantFix(t, f, 60, -33.5, -150.5)
	})
	t.Run("An RMC sentence with fewer than six fields gives ErrFormat", func(t *testing.T) {
		_, err := positionOf(t, "GPRMC,123519,A,4807.038,N,01131.000")
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("An RMC sentence with an unreadable latitude gives ErrFormat", func(t *testing.T) {
		_, err := positionOf(t, "GPRMC,123519,A,48x7.038,N,01131.000,E,,,230394,,")
		wantErr(t, err, product.ErrFormat)
	})
	t.Run("A sentence of another type such as GLL gives ErrFormat", func(t *testing.T) {
		_, err := positionOf(t, "GPGLL,4807.038,N,01131.000,E,123519,A")
		wantErr(t, err, product.ErrFormat)
	})
}

func TestReadTrack(t *testing.T) {
	t.Run("An empty text gives no fixes and zero bad lines", func(t *testing.T) {
		fixes, bad := product.ReadTrack("")
		if len(fixes) != 0 || bad != 0 {
			t.Errorf("fixes %d bad %d, want 0 0", len(fixes), bad)
		}
	})
	t.Run("Blank and whitespace-only lines are skipped and not counted as bad", func(t *testing.T) {
		fixes, bad := product.ReadTrack("\n" + exampleLine + "\n\n  \t \n")
		if len(fixes) != 1 || bad != 0 {
			t.Fatalf("fixes %d bad %d, want 1 0", len(fixes), bad)
		}
		wantFix(t, fixes[0], 45319, 48.1173, 11.516667)
	})
	t.Run("CRLF line endings are accepted", func(t *testing.T) {
		rmc2 := "GPRMC,123520,A,4807.038,N,01131.000,E,,,230394,,"
		fixes, bad := product.ReadTrack(exampleLine + "\r\n" + fixLine(rmc2) + "\r\n")
		if len(fixes) != 2 || bad != 0 {
			t.Errorf("fixes %d bad %d, want 2 0", len(fixes), bad)
		}
	})
	t.Run("Valid sentences of another type are skipped without being counted as bad", func(t *testing.T) {
		fixes, bad := product.ReadTrack(fixLine("GPGLL,4807.038,N,01131.000,E,123519,A") + "\n" + exampleLine)
		if len(fixes) != 1 || bad != 0 {
			t.Errorf("fixes %d bad %d, want 1 0", len(fixes), bad)
		}
	})
	t.Run("GGA with quality 0 and RMC with status V are skipped without being counted as bad", func(t *testing.T) {
		text := fixLine("GPGGA,123519,4807.038,N,01131.000,E,0,08,0.9,545.4,M,46.9,M,,") + "\n" + fixLine("GPRMC,123519,V,4807.038,N,01131.000,E,,,230394,,")
		fixes, bad := product.ReadTrack(text)
		if len(fixes) != 0 || bad != 0 {
			t.Errorf("fixes %d bad %d, want 0 0", len(fixes), bad)
		}
	})
	t.Run("A line that fails Parse is counted in bad", func(t *testing.T) {
		fixes, bad := product.ReadTrack("hello\n" + exampleLine)
		if len(fixes) != 1 || bad != 1 {
			t.Errorf("fixes %d bad %d, want 1 1", len(fixes), bad)
		}
	})
	t.Run("A line with a wrong checksum is counted in bad", func(t *testing.T) {
		fixes, bad := product.ReadTrack("$" + exampleBody + "*00")
		if len(fixes) != 0 || bad != 1 {
			t.Errorf("fixes %d bad %d, want 0 1", len(fixes), bad)
		}
	})
	t.Run("A GGA or RMC line whose Position gives ErrFormat is counted in bad", func(t *testing.T) {
		text := fixLine("GPGGA,123519,4807.038,N,01131.000,E") + "\n" + fixLine("GPRMC,123519,A,48x7.038,N,01131.000,E,,,,,")
		fixes, bad := product.ReadTrack(text)
		if len(fixes) != 0 || bad != 2 {
			t.Errorf("fixes %d bad %d, want 0 2", len(fixes), bad)
		}
	})
	t.Run("A non-GGA or RMC line with unreadable fields is not counted in bad", func(t *testing.T) {
		fixes, bad := product.ReadTrack(fixLine("GPGLL,zz,zz"))
		if len(fixes) != 0 || bad != 0 {
			t.Errorf("fixes %d bad %d, want 0 0", len(fixes), bad)
		}
	})
	t.Run("Fixes are returned in input order", func(t *testing.T) {
		text := fixLine("GPGGA,100000,4807.038,N,01131.000,E,1") + "\n" +
			fixLine("GPGGA,100500,4807.038,N,01131.000,E,1") + "\n" +
			fixLine("GPGGA,101000,4807.038,N,01131.000,E,1")
		fixes, bad := product.ReadTrack(text)
		if bad != 0 || len(fixes) != 3 {
			t.Fatalf("fixes %d bad %d, want 3 0", len(fixes), bad)
		}
		for i, want := range []int{36000, 36300, 36600} {
			if fixes[i].Seconds != want {
				t.Errorf("fixes[%d].Seconds = %d, want %d", i, fixes[i].Seconds, want)
			}
		}
	})
	t.Run("A fix with the same Seconds as the fix before it is left out", func(t *testing.T) {
		text := fixLine("GPGGA,123519,4807.038,N,01131.000,E,1") + "\n" + fixLine("GPGGA,123519,4808.000,N,01131.000,E,1")
		fixes, bad := product.ReadTrack(text)
		if bad != 0 || len(fixes) != 1 {
			t.Fatalf("fixes %d bad %d, want 1 0", len(fixes), bad)
		}
		wantFix(t, fixes[0], 45319, 48.1173, 11.516667)
	})
	t.Run("A fix whose Seconds equals an earlier fix that is not the one before it is kept", func(t *testing.T) {
		text := fixLine("GPGGA,123519,4807.038,N,01131.000,E,1") + "\n" +
			fixLine("GPGGA,123520,4807.038,N,01131.000,E,1") + "\n" +
			fixLine("GPGGA,123519,4808.000,N,01131.000,E,1")
		fixes, bad := product.ReadTrack(text)
		if bad != 0 || len(fixes) != 3 {
			t.Fatalf("fixes %d bad %d, want 3 0", len(fixes), bad)
		}
		if !near(fixes[2].Lat, 48+8.0/60) || fixes[2].Seconds != 45319 {
			t.Errorf("third fix = %+v", fixes[2])
		}
	})
}

func TestErrors(t *testing.T) {
	t.Run("ErrFormat, ErrChecksum and ErrNoFix are distinct errors returned by Parse and Position", func(t *testing.T) {
		_, e1 := product.Parse("x")
		wantErr(t, e1, product.ErrFormat)
		_, e2 := positionOf(t, "GPGGA,123519,4807.038,N,01131.000,E,0")
		wantErr(t, e2, product.ErrNoFix)
		_, e3 := product.Parse("$" + exampleBody + "*00")
		wantErr(t, e3, product.ErrChecksum)
		all := []error{product.ErrFormat, product.ErrChecksum, product.ErrNoFix}
		for i, a := range all {
			if a == nil {
				t.Fatalf("error value %d is nil", i)
			}
			for j, b := range all {
				if i != j && errors.Is(a, b) {
					t.Errorf("error values %d and %d are not distinct", i, j)
				}
			}
		}
	})
}
