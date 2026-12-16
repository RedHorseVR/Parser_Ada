------------------------------------------------------------------------------
--                                                                          --
--  FILENAME      : _TEST.ADA                                               --
--  LANGUAGE      : ADA                                                     --
--  DESCRIPTION   :                                                         --
--  CREATED ON    : 10:57:13 AM - 12:Dec:2026                               --
--  CREATED BY    :                                                         --
--  ORGANIZATION  :                                                         --
--  COPYRIGHT     :                                                         --
--  LICENSE       :                                                         --
--  VERSION       :                                                         --
--  LAST SAVED    : 11:02:56 AM - 12:Dec:2026                               --
--                                                                          --
--  ----------------------------------------------------------------------  --
--  Exported by VFlow from TEST.ADA.vfc | check 766cefca65e04c23            --
--  EXPORTED ON   : 11:02:56 AM - 12:Dec:2026                               --
--  BUILT WITH    : VFlow 2.0.318; Zygote IDE <<<<<<< HEAD                  --
--                                                                          --
------------------------------------------------------------------------------
-- ;@exportfingerprint sha256 679b0c525ff71292e331ba2671a211fc9729d3ee03dfa277e3ae759aa38b43d8

PRAGMA LIST(Off);  -- process
WITH Ada.Text_IO; USE Ada.Text_IO;
PROCEDURE Factorial IS
	FUNCTION Factorial(N : Integer) RETURN Integer IS
		BEGIN
		IF N <= 1
		THEN
			RETURN 1;
		ELSE
			RETURN N * Factorial(N - 1);
		END IF;
		EXCEPTION
		WHEN Numeric_Error =>
			Put(" !");
			return -1;
		
	END Factorial;
	BEGIN
	FOR I IN 2 .. 8 LOOP
		Put("Factorial of ");  -- process
		Put( Integer'IMAGE(I) );
		Put(" = ");
		Put_Line( Integer'IMAGE( Factorial(I) ) );
	END LOOP;
	FOR I IN 2 .. 8 LOOP
		Put("Factorial of ");  -- process
		Put( Integer'IMAGE(I) );
		Put(" = ");
		Put_Line( Integer'IMAGE( Factorial(I) ) );
	END LOOP;
END Factorial;
-- Export  Date: 10:44:26 PM - 04:Oct:2024.

-- VFlow export 11:02:56 AM - 12:Dec:2026  lines 31  chars 653  check v1:fca1a311
